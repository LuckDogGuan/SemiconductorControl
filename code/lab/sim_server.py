"""Local teaching simulator: motion and SCPI subset, never real hardware."""
import argparse, math, socketserver, threading, time
from collections import deque

class Motion:
    def __init__(self, duration=1.0, clock=time.monotonic):
        if not math.isfinite(duration) or duration <= 0:
            raise ValueError("duration must be positive")
        self.lock=threading.Lock(); self.clock=clock; self.duration=duration
        self.homed=False; self.pos=0.; self.start_pos=0.; self.target=0.
        self.started=0.; self.until=None; self.alarm=None
    def _advance(self):
        if self.until is not None:
            t=min(1.,max(0.,(self.clock()-self.started)/self.duration))
            self.pos=self.start_pos+(self.target-self.start_pos)*t
            if t>=1.: self.until=None
    def handle(self,line):
        with self.lock:
            self._advance()
            p=line.upper().split()
            if p==["STATUS?"]:
                state="FAULT" if self.alarm else "MOVING" if self.until is not None else "READY" if self.homed else "IDLE"
                return f"STATE={state};POS={self.pos:.2f};ALARM={self.alarm or 'NONE'}"
            if p==["STOP"]:
                self.until=None; return "OK"
            if p==["ESTOP"] or p==["FAULT","LIMIT"]:
                self.alarm="ESTOP" if p==["ESTOP"] else "LIMIT"
                self.homed=False; self.until=None; return "OK"
            if p==["RESET"]:
                if self.until is not None: return "ERR STATE"
                self.alarm=None; self.homed=False; return "OK"
            if p==["HOME"]:
                if self.alarm or self.until is not None: return "ERR STATE"
                self.homed=True; self.pos=0.; return "OK"
            if len(p)==2 and p[0]=="MOVE":
                try: x=float(p[1])
                except ValueError: return "ERR ARG"
                if not math.isfinite(x): return "ERR ARG"
                if self.alarm or not self.homed or self.until is not None: return "ERR STATE"
                if not 0<=x<=100: return "ERR LIMIT"
                self.start_pos=self.pos; self.target=x; self.started=self.clock()
                self.until=self.started+self.duration; return "OK"
            return "ERR COMMAND"

class Instrument:
    def __init__(self):
        self.errors=deque(maxlen=16); self.n=0; self.lock=threading.Lock()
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

FAULTS=("none","split","delay","disconnect","timeout","garbage","truncate")
class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def __init__(self,port,device,fault="none",fault_once=False,fault_command=""):
        if fault not in FAULTS: raise ValueError("unknown fault")
        self.device=device; self.fault=fault; self.fault_once=fault_once
        self.fault_command=fault_command.upper().strip(); self.injected=False; self.fault_lock=threading.Lock()
        super().__init__(("127.0.0.1",port),Handler)
    def response_fault(self,cmd):
        cmd=cmd.upper().strip()
        if self.fault_command and not (cmd==self.fault_command or cmd.startswith(self.fault_command+" ")): return "none"
        with self.fault_lock:
            if self.fault_once and self.injected: return "none"
            self.injected=True
            return self.fault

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
            fault=self.server.response_fault(cmd)
            if fault=="disconnect": return
            if fault=="timeout": continue  # command may already have taken effect; connection stays open
            if fault=="delay": time.sleep(2)  # only this client waits, never while holding device lock
            out=(result+"\n").encode("ascii")
            try:
                if fault=="garbage":
                    self.wfile.write(b"\xff\x00INVALID\n")
                elif fault=="truncate":
                    self.wfile.write(out[:max(1,len(out)//2)]); self.wfile.flush(); return
                elif fault=="split":
                    self.wfile.write(out[:2]); self.wfile.flush(); time.sleep(.08); self.wfile.write(out[2:])
                else: self.wfile.write(out)
                self.wfile.flush()
            except OSError: return

def main():
    p=argparse.ArgumentParser(); p.add_argument("mode",choices=["motion","scpi"])
    p.add_argument("--port",type=int); p.add_argument("--fault",choices=FAULTS,default="none")
    p.add_argument("--fault-once",action="store_true"); p.add_argument("--fault-command",default="")
    p.add_argument("--duration",type=float,default=1.0)
    a=p.parse_args()
    with Server(a.port or (15001 if a.mode=="motion" else 15002),Motion(a.duration) if a.mode=="motion" else Instrument(),a.fault,a.fault_once,a.fault_command) as s:
        print("Listening",s.server_address,"fault",a.fault,flush=True)
        try: s.serve_forever()
        except KeyboardInterrupt: pass
if __name__=="__main__": main()
