import subprocess,sys,os,select
p=subprocess.Popen([sys.executable,"pty_device.py"],stdout=subprocess.PIPE,text=True)
fd=None
try:
    line=p.stdout.readline(); path=line.strip().split(": ",1)[1]
    fd=os.open(path,os.O_RDWR|os.O_NOCTTY)
    os.write(fd,b"HOME\n")
    assert select.select([fd],[],[],3)[0], "PTY timeout"
    assert os.read(fd,128)==b"OK\n"
    print("PTY loopback: PASS")
finally:
    if fd is not None: os.close(fd)
    p.terminate(); p.wait(timeout=5)
