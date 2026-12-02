"""Two local processes, collect both logs and always clean up."""
import socket, subprocess, sys, time, tempfile, os
from pathlib import Path
with socket.socket() as s:
    s.bind(("127.0.0.1",0))
    port=s.getsockname()[1]
with tempfile.TemporaryDirectory() as tmp:
    paths=[Path(tmp)/"host.log",Path(tmp)/"equipment.log"]
    peers=[]
    ok=False
    try:
        for role,path in zip(("host","equipment"),paths):
            with path.open("wb") as log:
                peers.append(subprocess.Popen([sys.executable,"-u","gem_peer.py",role,"--port",str(port),"--demo"],stdout=log,stderr=subprocess.STDOUT,env={**os.environ,"PYTHONUTF8":"1"}))
            time.sleep(.7)
        deadline=time.monotonic()+25
        while time.monotonic()<deadline:
            if "GEM demo complete" in paths[0].read_text(encoding="utf-8",errors="replace"):
                ok=True
                break
            if any(p.poll() is not None for p in peers): break
            time.sleep(.3)
    finally:
        for p in peers:
            if p.poll() is None: p.terminate()
        for p in peers: p.wait(timeout=5)
        for role,path in zip(("host","equipment"),paths):
            print(role,path.read_text(encoding="utf-8",errors="replace")[-6000:])
    assert ok, "GEM smoke failed; inspect both logs"
    print("GEM peer smoke: PASS")
