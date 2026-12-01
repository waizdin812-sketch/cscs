"""Drive only the isolated local listen server. Store full-size frames in their phase."""
import csv
import os
import shutil
import sys
import time
from pathlib import Path

from PIL import ImageGrab

game = Path("/tmp/game")
mod = game / "cstrike"
evidence = Path("/phase2")

def capture(label, phase=evidence):
    ImageGrab.grab(xdisplay=os.environ["DISPLAY"]).save(phase / f"original-{label}.png")

def send(command):
    path = mod / "cscs-command.cfg"
    for _ in range(40):
        if not path.exists():
            break
        time.sleep(0.1)
    else:
        raise RuntimeError(f"Original client did not process preceding command: {command}")
    draft = path.with_suffix(".part")
    draft.write_text(command + "\n", encoding="ascii")
    draft.replace(path)
    for _ in range(40):
        if not path.exists():
            return
        time.sleep(0.025)
    raise RuntimeError(f"Original client did not accept {command}")

def collect_logs():
    for name in ("qconsole.log", "cstrike/qconsole.log", "cstrike/cscs-trace.csv"):
        src = game / name
        if src.exists():
            shutil.copyfile(src, evidence / src.name)
    for path in (mod/"addons/amxmodx/logs").glob("*.log"):
        if path.stat().st_mtime > started:
            shutil.copyfile(path, evidence / ("original-" + path.name))
    shutil.copyfile("/tmp/wine.log", evidence / "original-wine.log")

def observe():
    for _ in range(150):
        if (mod / "cscs-trace.csv").exists():
            break
        time.sleep(1)
    else:
        capture("startup-diagnostic")
        raise RuntimeError("reference plugin did not initialize")
    time.sleep(4)
    send("jointeam 2")
    time.sleep(0.4)
    send("joinclass 2; nst_choose_player gsg9")
    time.sleep(2)
    send("ref_pose; ref_rifle; ref_stock; ref_mark 1; ref_state")
    time.sleep(2)
    capture("standing")
    send("ref_mark 0")
    time.sleep(1)

started=time.time()
try:
    observe()
finally:
    collect_logs()
