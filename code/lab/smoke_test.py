"""Self-tests for provided server only, not student client implementation."""
import socket, threading, time
from sim_server import Server, Motion, Instrument

def check(device,test,fault="none",once=False,command=""):
    with Server(0,device,fault,once,command) as s:
        t=threading.Thread(target=s.serve_forever,daemon=True); t.start()
        try:
            with socket.create_connection(s.server_address,timeout=3) as c, c.makefile("rb") as f:
                def ask(cmd):
                    c.sendall((cmd+"\n").encode()); return f.readline().decode().strip()
                test(ask,c,f,s)
        finally: s.shutdown(); t.join()

def position(status): return float(status.split("POS=")[1].split(";")[0])
def motion(ask,c,f,s):
    assert ask("MOVE 10")=="ERR STATE"
    assert ask("HOME")=="OK" and ask("MOVE 100")=="OK"
    time.sleep(.2)
    st=ask("STATUS?"); assert "MOVING" in st and 0<position(st)<100,st
    # Another client interrupts while first client's motion is active.
    with socket.create_connection(s.server_address,timeout=2) as other, other.makefile("rb") as response:
        other.sendall(b"STOP\n"); assert response.readline()==b"OK\n"
    stopped=position(ask("STATUS?")); assert 0<stopped<100
    time.sleep(.15); assert position(ask("STATUS?"))==stopped
    assert ask("MOVE 90")=="OK"; assert ask("ESTOP")=="OK"
    assert "ALARM=ESTOP" in ask("STATUS?")
    assert ask("MOVE 20")=="ERR STATE"; assert ask("RESET")=="OK"
    assert ask("MOVE 20")=="ERR STATE"; assert ask("HOME")=="OK"
    assert ask("FAULT LIMIT")=="OK"; assert "ALARM=LIMIT" in ask("STATUS?")

def scpi(ask,c,f,s):
    assert "VIRTUAL-DMM" in ask("*IDN?")
    assert .9<float(ask("MEAS:VOLT?"))<1.1
    c.sendall(b"BAD:COMMAND\nSYST:ERR?\n")
    assert f.readline().startswith(b"-113")
    assert ask("SYST:ERR?").startswith("0,")
def split(ask,c,f,s): assert "VIRTUAL-DMM" in ask("*IDN?")
def disconnect(ask,c,f,s): assert ask("*IDN?")==""
def garbage(ask,c,f,s):
    c.sendall(b"*IDN?\n"); assert f.readline()==b"\xff\x00INVALID\n"
    assert "VIRTUAL-DMM" in ask("*IDN?")  # once only
def truncate(ask,c,f,s):
    c.sendall(b"*IDN?\n"); v=f.readline()
    assert v and not v.endswith(b"\n")
    assert f.readline()==b""
def timeout(ask,c,f,s):
    assert ask("HOME")=="OK"; c.sendall(b"MOVE 50\n")
    c.settimeout(.2)
    try: c.recv(64)
    except socket.timeout: pass
    else: raise AssertionError("expected no response")
    c.settimeout(3)
    # response was lost, but command executed; reconnect/inspect instead of replay.
    with socket.create_connection(s.server_address,timeout=3) as other, other.makefile("rb") as reply:
        other.sendall(b"STATUS?\n")
        st=reply.readline().decode()
        assert "MOVING" in st or position(st)==50,st
def deterministic():
    now=[100.0]; m=Motion(2.0,lambda: now[0])
    m.handle("HOME"); m.handle("MOVE 80"); now[0]+=1
    assert position(m.handle("STATUS?"))==40
    m.handle("STOP"); now[0]+=3
    assert position(m.handle("STATUS?"))==40
    m.handle("MOVE 80"); now[0]+=2
    assert position(m.handle("STATUS?"))==80

deterministic()
check(Motion(),motion); check(Instrument(),scpi)
check(Instrument(),split,"split"); check(Instrument(),disconnect,"disconnect")
check(Instrument(),garbage,"garbage",True); check(Instrument(),truncate,"truncate")
check(Motion(),timeout,"timeout",True,"MOVE")
print("Motion interpolation, multi-client STOP, ESTOP, SCPI and fault injection: PASS")
