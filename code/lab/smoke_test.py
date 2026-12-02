"""Real local socket smoke tests, not the student's client solution."""
import socket, threading, time
from sim_server import Server, Motion, Instrument
def check(device, test, fault="none"):
    with Server(0,device,fault) as s:
        t=threading.Thread(target=s.serve_forever,daemon=True); t.start()
        try:
            with socket.create_connection(s.server_address,timeout=3) as c, c.makefile("rb") as f:
                def ask(cmd):
                    c.sendall((cmd+"\n").encode()); return f.readline().decode().strip()
                test(ask,c,f)
        finally: s.shutdown(); t.join()
def motion(ask,c,f):
    assert ask("MOVE 10")=="ERR STATE"
    assert ask("HOME")=="OK"
    assert ask("MOVE 10")=="OK"
    time.sleep(.35)
    assert "POS=10.00" in ask("STATUS?")
    assert ask("FAULT LIMIT")=="OK"
    assert ask("MOVE 20")=="ERR STATE"
    assert ask("RESET")=="OK"
    assert ask("MOVE 20")=="ERR STATE"
def scpi(ask,c,f):
    assert "VIRTUAL-DMM" in ask("*IDN?")
    assert .9<float(ask("MEAS:VOLT?"))<1.1
    c.sendall(b"BAD:COMMAND\nSYST:ERR?\n")
    assert f.readline().startswith(b"-113")
    assert ask("SYST:ERR?").startswith("0,")
def split(ask,c,f): assert "VIRTUAL-DMM" in ask("*IDN?")
def disconnect(ask,c,f): assert ask("*IDN?")==""
check(Motion(),motion); check(Instrument(),scpi); check(Instrument(),split,"split"); check(Instrument(),disconnect,"disconnect")
print("TCP motion + SCPI + split + disconnect: PASS")
