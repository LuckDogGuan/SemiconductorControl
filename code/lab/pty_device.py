"""Linux PTY virtual serial device; use the printed /dev/pts/N in your client."""
import os,pty,tty,select
from sim_server import Motion
master,slave=pty.openpty()
tty.setraw(slave)
print("Serial endpoint:",os.ttyname(slave),flush=True)
dev=Motion(); buf=b""
try:
    while True:
        if not select.select([master],[],[],1)[0]: continue
        data=os.read(master,1024)
        if not data: break
        buf+=data
        if len(buf)>4096: buf=b""; continue
        while b"\n" in buf:
            line,buf=buf.split(b"\n",1)
            try: response=dev.handle(line.decode("ascii").strip())
            except UnicodeError: response="ERR ENCODING"
            os.write(master,(response+"\n").encode())
except KeyboardInterrupt: pass
finally: os.close(master); os.close(slave)
