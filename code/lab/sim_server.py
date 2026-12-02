"""Local learning-only TCP device and SCPI subset. No hardware control."""
import argparse, socketserver, threading, time
from collections import deque
class Motion:
    def __init__(self):
        self.lock=threading.Lock()
        self.homed=False; self.pos=0.; self.target=0.; self.until=0.; self.alarm=False
    def handle(self,line):
        with self.lock:
            if self.until and time.monotonic()>=self.until:
                self.pos=self.target; self.until=0.
            p=line.upper().split()
            if p==["STATUS?"]:
                return f"STATE={'FAULT' if self.alarm else 'MOVING' if self.until else 'READY' if self.homed else 'IDLE'};POS={self.pos:.2f}"
            if p==["HOME"] and not self.alarm and not self.until:
                self.homed=True; self.pos=0.; return "OK"
            if p==["STOP"]:
                self.until=0.; return "OK"
            if p==["FAULT","LIMIT"]:
                self.alarm=True; self.homed=False; self.until=0.; return "OK"
            if p==["RESET"]:
                self.alarm=False; self.homed=False; self.until=0.; return "OK"
            if len(p)==2 and p[0]=="MOVE":
                try: x=float(p[1])
                except ValueError: return "ERR ARG"
                if self.alarm or not self.homed or self.until: return "ERR STATE"
                if not 0<=x<=100: return "ERR LIMIT"
                self.target=x; self.until=time.monotonic()+.3; return "OK"
            return "ERR COMMAND"
class Instrument:
    def __init__(self): self.errors=deque(maxlen=16); self.n=0; self.lock=threading.Lock()
    def handle(self,line):
        with self.lock:
            cmd=line.upper().strip()
            if cmd=="*IDN?": return "LearningLab,VIRTUAL-DMM,0001,1.0"
            if cmd=="MEAS:VOLT?":
                self.n+=1; return str(round(1.0+((self.n%5)-2)*.02,3))
            if cmd=="MEAS:CURR?": return "0.012"
            if cmd=="SYST:ERR?": return self.errors.popleft() if self.errors else '0,"No error"'
            if cmd=="*CLS": self.errors.clear(); return None
            if cmd=="*OPC?": return "1"
            self.errors.append('-113,"Undefined header"')
            return None
class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def __init__(self,port,device,fault="none"):
        self.device=device; self.fault=fault
        super().__init__(("127.0.0.1",port),Handler)
class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(10)
        while True:
            try: raw=self.rfile.readline(1025)
            except OSError: return
            if not raw or len(raw)>1024 or not raw.endswith(b"\n"): return
            try: cmd=raw.decode("ascii").strip()
            except UnicodeError: return
            result=self.server.device.handle(cmd)
            print(f"{self.server.server_address[1]} {cmd!r} -> {result!r}",flush=True)
            if result is None: continue
            if self.server.fault=="disconnect": return
            if self.server.fault=="delay": time.sleep(2)
            out=(result+"\n").encode("ascii")
            try:
                if self.server.fault=="split":
                    self.wfile.write(out[:2]); self.wfile.flush(); time.sleep(.08); self.wfile.write(out[2:])
                else: self.wfile.write(out)
                self.wfile.flush()
            except OSError: return
def main():
    p=argparse.ArgumentParser(); p.add_argument("mode",choices=["motion","scpi"])
    p.add_argument("--port",type=int); p.add_argument("--fault",choices=["none","split","delay","disconnect"],default="none")
    a=p.parse_args()
    with Server(a.port or (15001 if a.mode=="motion" else 15002),Motion() if a.mode=="motion" else Instrument(),a.fault) as s:
        print("Listening",s.server_address,"fault",a.fault,flush=True)
        try: s.serve_forever()
        except KeyboardInterrupt: pass
if __name__=="__main__": main()
