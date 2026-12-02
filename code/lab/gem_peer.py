"""Optional real HSMS/SECS-II session via secsgem==0.3.0."""
import argparse, logging, threading
import secsgem.common, secsgem.gem, secsgem.hsms, secsgem.secs.functions
p=argparse.ArgumentParser()
p.add_argument("role",choices=["host","equipment"]); p.add_argument("--port",type=int,default=15003)
a=p.parse_args()
logging.basicConfig(level=logging.DEBUG)
is_host=a.role=="host"
settings=secsgem.hsms.HsmsSettings(address="127.0.0.1",port=a.port,
    connect_mode=secsgem.hsms.HsmsConnectMode.PASSIVE if is_host else secsgem.hsms.HsmsConnectMode.ACTIVE,
    device_type=secsgem.common.DeviceType.HOST if is_host else secsgem.common.DeviceType.EQUIPMENT)
handler=(secsgem.gem.GemHostHandler if is_host else secsgem.gem.GemEquipmentHandler)(settings)
ready=threading.Event()
handler.events.handler_communicating += lambda *args,**kwargs: ready.set()
handler.enable()
try:
    if not ready.wait(35): raise SystemExit("Communication timeout; inspect both logs")
    print("GEM communication established",flush=True)
    if is_host:
        result=handler.send_and_waitfor_response(secsgem.secs.functions.SecsS01F01())
        if result is None: raise SystemExit("S1F2 timeout")
        print("S1F1 response:",result,flush=True)
    else:
        threading.Event().wait()
except KeyboardInterrupt: pass
finally: handler.disable()
