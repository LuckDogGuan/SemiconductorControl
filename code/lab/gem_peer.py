"""Teaching Host/EAP simulator and optional reference Equipment; local only."""
import argparse, logging, threading, time
import secsgem.common, secsgem.gem, secsgem.hsms, secsgem.secs.functions
p=argparse.ArgumentParser()
p.add_argument("role",choices=["host","equipment"]); p.add_argument("--port",type=int,default=15003)
p.add_argument("--demo",action="store_true",help="Exercise START/STOP plus reference alarm/event")
a=p.parse_args()
logging.basicConfig(level=logging.DEBUG)
is_host=a.role=="host"
settings=secsgem.hsms.HsmsSettings(address="127.0.0.1",port=a.port,
    connect_mode=secsgem.hsms.HsmsConnectMode.PASSIVE if is_host else secsgem.hsms.HsmsConnectMode.ACTIVE,
    device_type=secsgem.common.DeviceType.HOST if is_host else secsgem.common.DeviceType.EQUIPMENT)
handler=(secsgem.gem.GemHostHandler if is_host else secsgem.gem.GemEquipmentHandler)(settings)
ready=threading.Event(); alarm=threading.Event(); event=threading.Event()
def seen_alarm(*args,**kwargs):
    print("Host received S5F1 alarm",flush=True); alarm.set()
def seen_event(*args,**kwargs):
    print("Host received S6F11 event",flush=True); event.set()
handler.events.handler_communicating += lambda *args,**kwargs: ready.set()
if is_host:
    handler.events.alarm_received += seen_alarm
    handler.events.collection_event_received += seen_event
    # Fixed demo report mapping; dynamic S2F33/F35/F37 is optional.
    handler.report_subscriptions[1000] = [1001]
def exchange(message,label):
    result=handler.send_and_waitfor_response(message)
    if result is None: raise RuntimeError(label+" timeout")
    print(label,result,flush=True)
    return result
handler.enable()
try:
    if not ready.wait(35): raise SystemExit("Communication timeout; inspect both logs")
    print("GEM communication established",flush=True)
    if is_host:
        exchange(secsgem.secs.functions.SecsS01F01(),"S1F1 response:")
        if a.demo:
            exchange(handler.stream_function(1,3)([]),"S1F4 response:")
            # Reference Equipment may reject commands. ACK is not motion completion.
            for cmd in ("START","STOP"):
                result=handler.send_remote_command(cmd,[])
                print("S2F42",cmd,result,flush=True)
            if not alarm.wait(10) or not event.wait(10):
                raise RuntimeError("Expected reference alarm/event did not arrive")
            print("GEM demo complete",flush=True)
    else:
        if a.demo:
            time.sleep(1)
            exchange(handler.stream_function(5,1)({"ALCD":128,"ALID":100,"ALTX":"Teaching alarm"}),"S5F2 response:")
            exchange(handler.stream_function(6,11)({"DATAID":1,"CEID":100,"RPT":[{"RPTID":1000,"V":["DEMO_READY"]}]}),"S6F12 response:")
        threading.Event().wait()
except KeyboardInterrupt: pass
finally: handler.disable()
