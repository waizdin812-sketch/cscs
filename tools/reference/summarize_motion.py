"""Summarize each original input replay. Distances use GoldSrc map units."""
import csv
import itertools
import math
import statistics
import sys
from pathlib import Path

folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path("cscs/tmp/phase2")



def first(rows, condition):
    return next(i for i,row in enumerate(rows) if condition(row))


def distance(a,b):
    return math.hypot(a["x"]-b["x"], a["y"]-b["y"])


def summarize(filename):
  with (folder / filename).open() as file:
    records = list(csv.DictReader(file))
  result=[]
  for n,group in itertools.groupby(records,lambda row:row["run"]):
    if n=="1":continue
    rows=[{k:v if k in ("model","anim") else float(v) for k,v in row.items()} for row in group]
    dt=[b["t"]-a["t"] for a,b in zip(rows,rows[1:]) if b["t"]>a["t"]]
    forward=first(rows,lambda r:r["buttons"]==8)
    release=forward+first(rows[forward:],lambda r:r["buttons"]!=8)
    stop=release+first(rows[release:],lambda r:r["vx"]==r["vy"]==0)
    right=first(rows,lambda r:r["buttons"]==1024)
    stopped=right+first(rows[right:],lambda r:r["t"]>rows[right]["t"]+.3 and r["vx"]==r["vy"]==0)
    airborne=first(rows,lambda r:2.7<r["t"]<3.9 and not r["ground"])
    land=airborne+first(rows[airborne:],lambda r:r["ground"])
    shots=[b["t"] for a,b in zip(rows,rows[1:]) if a["weapon"]==b["weapon"]==22 and a["clip"]>b["clip"]]
    burst=[t for t in shots if 4.65<t<8.9]
    cadence=[b-a for a,b in zip(burst,burst[1:])]
    reload_at=first(rows,lambda r:r["buttons"]==8192)
    transfer=first(rows,lambda r:r["reserve"]==60)
    knife=first(rows,lambda r:r["weapon"]==29)
    equip=knife+first(rows[knife:],lambda r:r["weapon"]==22)
    tap=[t for t in shots if 3.8<t<4.6]
    kick=first(rows,lambda r:3.8<r["t"]<4.6 and abs(r["punch"])>.01)
    settled=kick+first(rows[kick:],lambda r:abs(r["punch"])<.01)
    item=dict(run=n,role=rows[0]["model"],frames=len(rows),median_frame_ms=statistics.median(dt)*1000,
              p95_frame_ms=statistics.quantiles(dt,n=20)[18]*1000,
              held_s=rows[release]["t"]-rows[forward]["t"], distance_held=distance(rows[forward-1],rows[release-1]),
              braking_distance=distance(rows[release-1],rows[stop]),braking_s=rows[stop]["t"]-rows[release]["t"],
              speed=max(math.hypot(r["vx"],r["vy"]) for r in rows[forward:release]),
              strafe_distance=distance(rows[right-1],rows[stopped]),jump_height=max(r["z"] for r in rows[airborne:land])-rows[airborne-1]["z"],
              airborne_s=rows[land]["t"]-rows[airborne]["t"],tap=len(tap),kick_settle_s=rows[settled]["t"]-rows[kick]["t"],
              hold_shots=len(burst),median_cadence_s=statistics.median(cadence),reload_s=rows[transfer]["t"]-rows[reload_at]["t"],
              knife_before_clip=rows[knife-1]["clip"],reequipped_clip=rows[equip]["clip"],
              reequipped_to_shot_s=min(t for t in shots if t>=rows[equip]["t"])-rows[equip]["t"],
              final_clip=rows[-1]["clip"],final_reserve=rows[-1]["reserve"])
    item.update(first_response=shots[0]-next(r["t"] for r in rows if 3.8<r["t"]<4.6 and r["buttons"]==1),
                kick_peak=max(abs(r["punch"]) for r in rows if 3.8<r["t"]<4.65),
                penultimate_clip=rows[knife-1]["clip"], penultimate_reserve=rows[knife-1]["reserve"],
                x_end=rows[-1]["x"],y_end=rows[-1]["y"])
    if filename=="cscs-trace.csv":
        assert item["tap"]==1 and item["hold_shots"]==29 and item["knife_before_clip"]==item["reequipped_clip"] and item["speed"]>229
    result.append(item)
  assert len(result)==6
  return result

if __name__=="__main__":
    for source,dest in (("cscs-trace.csv","original-motion-summary.csv"), ("godot-trace.csv","godot-motion-summary.csv")):
        result=summarize(source)
        with (folder/dest).open("w") as file:
            w=csv.DictWriter(file,result[0].keys());w.writeheader()
            for row in result:w.writerow({k:round(v,4) if isinstance(v,float) else v for k,v in row.items()})
