"""Drive only the isolated local listen server. Store full-size frames in their phase."""
import csv
import os
import shutil
import sys
import time
from pathlib import Path

from display import click, key, grab
from concurrent.futures import ThreadPoolExecutor

game = Path("/tmp/game")
mod = game / "cstrike"
kind = sys.argv[1] if len(sys.argv)>1 else "phase2"
subcase=kind.split("-",1)[1] if "-" in kind else ""
retry21 = kind=="phase2-retry21"
if kind in ("phase5-objective","phase5-infection","phase5-bioresults","phase5-humanwin","phase5-defuse","phase5-scopes","phase4-catalog","phase2-terrain","phase2-gait"): kind=kind.split("-")[0]
if retry21: kind="phase2"
if kind not in ("phase2","phase3","phase4","phase5"): raise ValueError(kind)
evidence = Path("/") / kind
if subcase:
    evidence = evidence / ("reference-"+subcase)
    evidence.mkdir(exist_ok=True)

def capture(label, phase=evidence):
    grab().save(phase / f"original-{label}.png")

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
    for _ in range(480):
        if not path.exists():
            return
        time.sleep(0.025)
    raise RuntimeError(f"Original client did not accept {command}")

def collect_logs():
    for name in ("qconsole.log", "cstrike/qconsole.log", "cstrike/cscs-trace.csv", "cstrike/cscs-account.csv","cstrike/cscs-object.csv"):
        src = game / name
        if src.exists():
            shutil.copyfile(src, evidence / src.name)
    for path in (mod/"addons/amxmodx/logs").glob("*.log"):
        if path.stat().st_mtime > started:
            shutil.copyfile(path, evidence / ("original-" + path.name))
    shutil.copyfile("/tmp/wine.log", evidence / "original-wine.log")

def observe():
    for tick in range(120):
        if tick and tick%20==0:
            collect_logs()
            capture("startup-diagnostic")
            print("Waiting for original map",tick,flush=True)
        if (mod / "cscs-trace.csv").exists():
            break
        time.sleep(1)
    else:
        capture("startup-diagnostic")
        raise RuntimeError("reference plugin did not initialize")
    print("Plugin initialized", flush=True)
    time.sleep(4)
    key(0xff0d)
    click(362,562)
    time.sleep(.3)
    click(335,238)
    time.sleep(.4)
    key(ord("2"))
    time.sleep(.3)
    send("nst_choose_player gsg9")
    time.sleep(.5)
    for _ in range(3):
        frame=grab()
        if max(frame.getpixel((245,125))[:3])>45: break
        click(327,433)
        time.sleep(.3)
        frame=grab()
        if max(frame.getpixel((245,125))[:3])>45: break
        key(0xff1b)
        time.sleep(.3)
    wait_actor("gsg9")
    time.sleep(1)
    send("ref_pose; ref_rifle; ref_stock; ref_mark 1; ref_state")
    time.sleep(2)
    capture("standing")
    send("ref_mark 0")
    time.sleep(0.25)
    with (mod / "cscs-trace.csv").open() as f:
        sample=list(csv.DictReader(f))
    print("Alive standing samples", len(sample), sample[-1:] if sample else "", flush=True)
    if not sample:
        raise RuntimeError("No live player after jointeam / joinclass")
    if kind == "phase2" and subcase=="gait": run_gait()
    elif kind == "phase2" and subcase=="terrain": run_terrain()
    elif kind == "phase2": run_trials()
    elif kind == "phase3": run_buys()
    elif kind == "phase4": run_catalog()
    elif kind == "phase5": run_modes()

def run_buys():
    original_buys("gsg9","ref_pose","m4a1","aug","ak47")
    original_buys("leet","ref_site t","ak47","sg552","m4a1")

def original_buys(role,warp,first,second,forbidden):
    send("nst_choose_player "+role)
    wait_actor(role)
    time.sleep(7)
    send("mp_freezetime; mp_buytime; mp_startmoney; mp_roundtime; mp_c4timer; amxx plugins; meta list")
    send(warp)
    time.sleep(.55)
    send("drop weapon_m4a1; ref_cash 800")
    time.sleep(.45)
    checkpoint(role+"-default")
    send(first)
    time.sleep(.4)
    checkpoint(role+"-insufficient")
    send("ref_cash 16000")
    for weapon in (first,second,forbidden):
        send(weapon)
        time.sleep(.45)
        checkpoint(role+"-"+weapon)
        capture(role+"-"+weapon)
    send("ref_outside; ref_cash 16000")
    time.sleep(1)
    send(first)
    time.sleep(.45)
    checkpoint(role+"-outside")

def wait_actor(role, rifle=False):
    for attempt in range(55):
        send("ref_account ready")
        time.sleep(.15)
        path=mod/"cscs-account.csv"
        if path.exists():
            rows=[r for r in csv.reader(path.read_text().splitlines()) if r[0]=="ready" and r[2]=="1"]
            if rows and not rifle and attempt in (3,16,34):
                last = rows[-1]
                if last[4]=="0" and role=="gsg9":
                    if attempt==16 or last[5]!="2": send("jointeam 2")
                    send("joinclass 2; nst_choose_player gsg9")
                elif last[4]=="1" and last[7]!=role:
                    send("nst_choose_player "+role)
            if rows and rows[-1][4]=="1" and rows[-1][7]==role:
                if not rifle or (rows[-1][10:13]==["22","30","90"] and rows[-1][15].endswith("/v_m4a1.mdl")):
                    return
                send("ref_rifle; ref_stock")
        time.sleep(.16)
    raise RuntimeError("Actor did not reach fixture: "+role)

def checkpoint(label):
    send("ref_account "+label)
    time.sleep(.15)

def run_catalog():
    menu=(mod/"resource/UI")
    import re
    for team,roles in (("CT",("gsg9","urban","sas","choijiyoon","natasha","lciay","gign","chngirl01")),
                       ("TER",("leet","arctic","yuri","yuri2","jennifer","ritsuka","guerilla","jpngirl01"))):
        for index,role in enumerate(roles):
            send(f"nst_choose_player {role}")
            if index==0: wait_actor(role)
            time.sleep(.85)
            checkpoint(role)
            send(f"weapon_knife; nst_choose_player {role}")
            time.sleep(.75)
            checkpoint(role+"-knife")
            send("ref_rifle")
            time.sleep(.2)
            if role in ("yuri","yuri2","lciay"): capture("role-"+role)
        send("ref_pose" if team=="CT" else "ref_site t")
        time.sleep(.5)
        send("mp_buytime 99; nst_wpn_buy_time 999")
        commands=[]
        for resource in sorted(menu.glob("Buy*_"+team+".res")):
            if "Equipment" in resource.name: continue
            text=resource.read_bytes().decode("latin-1")
            commands.extend(c for c in re.findall(r'"command"\s*"([^"]+)"',text,re.I) if c!="vguicancel")
        weapon_cfg=(mod/"addons/amxmodx/configs/nst_wpn.ini").read_text(encoding="utf-8-sig")
        customs=[re.search(r"\[model\]([^\[]+)",line).group(1) for line in weapon_cfg.splitlines() if line.startswith("[type]") and "[buy]1" in line]
        for command in commands+["nst_buy_wpn "+item for item in customs]:
            label=team+"_"+command.replace(" ","_")
            send("ref_cash 16000")
            send(command)
            time.sleep(.28)
            pistols={"glock":"glock18", "fn57":"fiveseven", "elites":"elite",
                     "usp":"usp", "p228":"p228", "deagle":"deagle"}
            if command in pistols:
                send("weapon_"+pistols[command])
                time.sleep(.2)
            checkpoint(label)
        if team=="CT":
            send("nst_wpn")
            time.sleep(.4)
            capture("nst-weapon-menu")
            send("menuselect 10")
    send("bot_difficulty 1; bot_add_ct; bot_add_t")
    for i in range(12):
        time.sleep(1)
        checkpoint("bot-"+str(i))
        if i in (1,9): capture("bot-"+str(i))

def run_modes():
    if subcase=="scopes":
        run_scopes()
        return
    if subcase=="defuse":
        run_defuse()
        return
    if subcase=="objective":
        run_objective()
        return
    if subcase in ("infection","bioresults","humanwin"):
        if "live" in sys.argv and subcase=="humanwin": bio_humans()
        elif "live" in sys.argv and subcase=="bioresults": bio_results()
        elif "live" in sys.argv: observe_infection()
        else: run_infection()
        return
    run_objective()
    run_infection()

def run_objective():
    send("mp_autoteambalance 0; mp_limitteams 0; bot_quota 0; bot_stop 1; nst_choose_player yuri2")
    wait_actor("yuri2")
    send("bot_add_ct; bot_stop 1")
    time.sleep(2)
    send("sv_restart 1")
    time.sleep(9)
    for case in ("elimination","a","b"):
        checkpoint(case+"-allocation")
        send("ref_object "+case+"-allocation")
        if case=="elimination":
            send("ref_eliminate 1")
            time.sleep(8)
            continue
        send("ref_site "+case)
        time.sleep(.8)
        send("weapon_c4")
        time.sleep(1.3)
        checkpoint(case+"-before")
        send("ref_object "+case+"-before; +attack")
        if case=="a":
            time.sleep(1.3)
            send("-attack")
            time.sleep(.5)
            checkpoint("a-interrupted")
            send("+attack")
        time.sleep(3.9)
        send("-attack; ref_object "+case+"-after")
        checkpoint(case+"-planted")
        capture("site-"+case+"-active")
        send("ref_eliminate 1; ref_object "+case+"-last-t-out")
        if case=="a":
            time.sleep(46)
            capture("a-expiry")
        else:
            time.sleep(2)
        checkpoint(case+"-result")
        send("sv_restart 1")
        time.sleep(8.5)

def run_scopes():
    for item,cmd in (("awp","awp"),("m4a1scope","nst_buy_wpn m4a1scope")):
        send("ref_pose; ref_cash 16000; mp_buytime 99; nst_wpn_buy_time 999")
        time.sleep(.4)
        send(cmd)
        time.sleep(1.5)
        checkpoint(item+"-equipped")
        for i in range(3):
            send("+attack2")
            time.sleep(.07)
            send("-attack2")
            time.sleep(.6)
            checkpoint(item+"-zoom-"+str(i))
            if i==0:capture(item+"-scope")
        send("+attack")
        time.sleep(.04)
        send("-attack")
        time.sleep(.3)
        checkpoint(item+"-shot")
        # Buying a primary drops the previous weapon at the spawn. Move before
        # dropping the sampled gun so the original touch test sees a single box.
        send("ref_warp 528 1300 -466 90" if item=="awp" else "ref_warp 815 1160 -466 180")
        time.sleep(.5)
        send("drop")
        time.sleep(.95)
        checkpoint(item+"-drop")
        send("ref_loot "+item)
        time.sleep(.8)
        checkpoint(item+"-pickup")

def run_defuse():
    send("mp_autoteambalance 0; mp_limitteams 0; bot_quota 0; bot_stop 1; nst_choose_player yuri2")
    wait_actor("yuri2")
    send("bot_add_ct; bot_stop 1")
    time.sleep(2)
    for site_name,kit in (("a",0),("b",1)):
        send("ref_defuse_fixture t; sv_restart 1")
        time.sleep(10)
        send("ref_site "+site_name)
        time.sleep(1)
        send("weapon_c4")
        time.sleep(1.4)
        send("+attack")
        time.sleep(4)
        send("-attack; ref_object planted-"+site_name)
        send("ref_defuse_fixture "+str(kit))
        time.sleep(.8)
        send("+use")
        time.sleep(1.2)
        send("-use")
        time.sleep(.6)
        send("+use")
        time.sleep(6 if kit else 11)
        send("-use")
        checkpoint("defuse-"+site_name+"-"+str(kit))
        capture("defuse-"+site_name)

def run_infection():
    import shutil
    send("nst_choose_mod")
    time.sleep(.6)
    capture("mode-list")
    send("menuselect 4")
    time.sleep(.7)
    configs=mod/"addons/amxmodx/configs"
    active=sorted(p.name for p in configs.glob("plugins-*.ini"))
    (evidence/"original-mode-plugin-files.txt").write_text("\n".join(active))
    if "plugins-nstzb3.ini" not in active: raise RuntimeError("Mode menu selected "+repr(active))
    capture("mode-selected")
    send("quit")

def observe_infection():
    send("amxx plugins; meta list; bot_add_t; bot_add_ct; bot_add_t; sv_restart 1")
    time.sleep(.65)
    send("bot_quota 3; bot_stop 0")
    for i in range(19):
        time.sleep(2)
        checkpoint("bio-"+str(i))
        if i in (1,8,11,15,18): capture("bio-"+str(i))
    send("nst_zb3_delay; mp_roundtime; status")

def bio_humans():
    send("amxx plugins; bot_add_t; bot_add_ct; bot_add_t; bot_stop 1; sv_restart 1")
    time.sleep(28.5)
    checkpoint("last-infected-before")
    send("ref_remove_one")
    for i in range(6):
        time.sleep(.8)
        checkpoint("last-infected-after-"+str(i))
        if i in (0,3):capture("human-result-"+str(i))

def bio_results():
    send("amxx plugins; meta list; bot_add_t; bot_add_ct; bot_add_t; bot_stop 1; mp_roundtime 1; sv_restart 1")
    time.sleep(3)
    for i in range(34):
        time.sleep(2)
        checkpoint("timeout-"+str(i))
        if i in (10,30,33): capture("timeout-"+str(i))
    send("mp_roundtime 3; sv_restart 1")
    time.sleep(29)
    for i in range(6):
        checkpoint("contact-before-"+str(i))
        send("ref_contact")
        time.sleep(1.7)
        checkpoint("contact-after-"+str(i))
        if i in (0,2,5): capture("contact-"+str(i))
        if i==0:
            send("ref_remove_one")
            for j in range(4):
                time.sleep(1.3)
                checkpoint("respawn-"+str(j))
    send("nst_zb3_delay; mp_roundtime; status")

def run_gait():
    with (evidence/"original-gait-frames.csv").open("w") as log:
        writer=csv.writer(log)
        writer.writerow(("run","role","weapon","frame","requested_t","actual_t"))
        for run,role,weapon in ((301,"gsg9","m4a1"),(302,"yuri2","knife")):
            send("nst_choose_player "+role)
            wait_actor(role)
            time.sleep(7)
            send("ref_rifle; ref_pose" if weapon=="m4a1" else "weapon_knife; ref_pose")
            time.sleep(1.6)
            checkpoint(role+"-"+weapon+"-start")
            send(f"ref_gait {run}")
            with ThreadPoolExecutor(max_workers=2) as pool:
                pending=[]
                for i in range(17):
                    target=.55+.05*i
                    deadline=time.monotonic()+7
                    while time.monotonic()<deadline:
                        try:
                            n,t=(mod/"cscs-clock.txt").read_text().split(",")
                            if int(n)==run and float(t)>=target:break
                        except (FileNotFoundError, ValueError):pass
                        time.sleep(.004)
                    else: raise RuntimeError("Gait clock stopped")
                    frame=grab()
                    name=f"gait-{role}-{i:02d}"
                    pending.append(pool.submit(frame.save,evidence/("original-"+name+".png")))
                    writer.writerow((run,role,weapon,name,round(target,3),t))
                for fut in pending:fut.result()
            time.sleep(1.4)
            send("ref_mark 0; -forward")
            time.sleep(.3)

def run_terrain():
    import struct
    import re
    data=(mod/"maps/cf_dust.bsp").read_bytes()
    off,n=struct.unpack_from("<ii",data,4)
    entities=[dict(re.findall(r'"([^"]+)"\s*"([^"]*)"',block)) for block in re.findall(r"\{([^{}]+)\}",data[off:off+n].decode("latin1"))]
    spawns=[e for e in entities if e.get("classname") in ("info_player_start","info_player_deathmatch")]
    jobs=[]
    for i,e in enumerate(spawns):
        jobs.append((100+i,e["classname"],e["origin"],float(e.get("angles","0 0 0").split()[1])))
    for i in range(3):
        jobs.append((200+i,"slope","-1767.868 1002.390 45.884",0))
        jobs.append((210+i,"stairs","-882.476 -1240.000 54.009",180))
    send("ref_rifle; ref_stock")
    time.sleep(7)
    for run,label,origin,yaw in jobs:
        send(f"ref_warp {origin} {yaw}")
        time.sleep(.55)
        send(f"ref_mark {run}")
        time.sleep(.12)
        send("+forward")
        time.sleep(.12 if run<200 else .14)
        send("-forward")
        time.sleep(.55)
        send("ref_mark 0")
        if run in (200,210):capture(label+"-route")
    manifest=evidence/"inputs.csv"
    with manifest.open("w") as f:
        w=csv.writer(f);w.writerow(("run","location","spawn_xyz","yaw"));w.writerows(jobs)

def run_trials():
    from collections import deque
    (evidence/"original-keyframes.csv").write_text("run,frame,requested,server_before_capture\n")
    for role_index,role in enumerate(("gsg9","yuri2"),1):
        if retry21 and role_index!=2: continue
        send("nst_choose_player "+role)
        wait_actor(role)
        time.sleep(7)  # Original mp_freezetime is six seconds after the team-change round.
        for repeat in range(1,4):
            if retry21 and repeat!=1: continue
            run=role_index*10+repeat
            send("ref_rifle; ref_stock; ref_pose")
            wait_actor(role, rifle=True)
            time.sleep(1.5)
            targets=[(.22+i*.10,f"{role}-stride-{i:02d}") for i in range(8)]
            targets.extend([(3.1,f"{role}-jump"),(4.07,f"{role}-first-shot"),(5.2,f"{role}-fire"),
                            (9.35,f"{role}-reload"),(12.05,f"{role}-reload-end"),(13.8,f"{role}-draw-knife"),
                            (14.78,f"{role}-knife"),(15.72,f"{role}-draw-rifle")])
            shots=deque(targets if repeat==1 else [])
            send(f"ref_sequence {run}")
            deadline=time.monotonic()+45
            with ThreadPoolExecutor(max_workers=2) as pool:
                pending=[]
                while time.monotonic()<deadline:
                    try:
                        actual_run,elapsed=(mod/"cscs-clock.txt").read_text().split(",")
                        elapsed=float(elapsed)
                    except (ValueError, FileNotFoundError):
                        time.sleep(.01)
                        continue
                    if int(actual_run)==run:
                        if shots and elapsed>=shots[0][0]:
                            planned,name=shots.popleft()
                            frame=grab()
                            pending.append(pool.submit(frame.save,evidence / f"original-{name}.png"))
                            with (evidence / "original-keyframes.csv").open("a") as log:
                                print(run,name,planned,elapsed,sep=",",file=log)
                        if elapsed>=18.15: break
                    time.sleep(.008)
                else:
                    raise RuntimeError(f"Timed out running original input sequence {run}")
                for future in pending: future.result()
            time.sleep(.25)
            send("ref_mark 0")
            time.sleep(.15)
            shutil.copyfile(mod / "cscs-trace.csv", evidence / "cscs-trace.csv")
            print("Finished sequence",run,role,flush=True)

started=time.time()
try:
    observe()
finally:
    collect_logs()
