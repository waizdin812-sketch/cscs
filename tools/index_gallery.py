"""Index and verify a completed Windows catalog-gallery capture inside cscs/tmp."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[1]
TMP = PROJECT / "tmp"


def build(run):
    run = run.resolve(strict=True)
    run.relative_to(TMP)
    report = json.loads((run / "match-Windows-catalog-gallery.json").read_text())
    if report["failures"] or report["platform"] != "Windows":
        raise ValueError(report)
    catalog = json.loads((PROJECT / "assets/catalog.json").read_text())
    folder = run / "catalog"
    recorded = set(report["files"])
    used = set()
    index = ["# 第六至九阶段截图索引", "",
             f"全部为 Windows x64 重建版在 Wine 下渲染的 1280×720 PNG。启动文件、驱动脚本及 SHA-256 记录见[本次截图输入]({run.relative_to(TMP)}/inputs.sha256)。",
             "", "角色按 ID 展示选角海报和第三人称外观，武器按独立 ID 展示局内持械。拍摄时固定资金、计时、稀有身份和动作姿态，以便逐件比较。", ""]
    previews = []
    def image_link(stem, label):
        if stem not in recorded:
            raise ValueError("Missing screenshot: "+stem)
        path = folder / (stem+".png")
        with Image.open(path) as image:
            if image.size != (1280,720) or image.format != "PNG":
                raise ValueError(path)
            image.verify()
        used.add(stem)
        return f"[{label}]({path.relative_to(TMP).as_posix()})"
    for team in ("CT","T"):
        index.extend([f"## {team} 普通角色", "", "| ID | 名称 | 画面 |", "| --- | --- | --- |"])
        for key,role in catalog["roles"].items():
            if role["team"] != team: continue
            base = "roles/"+key
            links = [image_link(base+"/menu","选角"),image_link(base+"/body","局内")]
            index.append(f"| `{key}` | {role['name']} | {' · '.join(links)} |")
            previews.append((team,base+"/body",role["name"],key))
        index.append("")
    for slot,label in (("primary","主武器"),("secondary","副武器"),("melee","近战"),("grenade","投掷物"),("objective","任务道具")):
        index.extend([f"## {label}", "", "| ID | 名称 | 画面 |", "| --- | --- | --- |"])
        for key,w in catalog["weapons"].items():
            if w["slot"] != slot: continue
            stem = "weapons/"+key
            links = [image_link(stem,"局内")]
            if "alternate" in w: links.append(image_link(stem+"-alternate","第二形态"))
            index.append(f"| `{key}` | {w['name']} | {' · '.join(links)} |")
            previews.append((label,stem,w["name"],key))
        index.append("")
    index.extend(["## 生化身份", "", "| 身份 | 形态 | 画面 |","| --- | --- | --- |"])
    special=[("hero","英雄","标准生化Ⅲ")]
    for key,c in catalog["bio"]["classes"].items():
        special.extend([(key+"-host",c["name"],"宿主"),(key+"-origin",c["name"],"首名／进化外观")])
    special.extend((k,c["name_label"],"ZP 自定义") for k,c in catalog["bio"]["custom"].items())
    for key,name,form in special:
        stem="special/"+key
        index.append(f"| {name} | {form} | {image_link(stem+'-hands','第一人称')} · {image_link(stem+'-body','第三人称')} |")
        previews.append(("生化身份",stem+"-body",name,key))
    index.extend(["","## 辅助装备","",image_link("equipment/shield","CT 持盾")+" · "+image_link("equipment/night-vision","夜视镜"),""])
    if used!=recorded: raise ValueError("Unindexed screenshots: "+str(recorded-used))
    font = ImageFont.truetype(str(PROJECT / "assets/ui/NotoSansSC.ttf"),15)
    overview=folder/"overview"
    overview.mkdir(exist_ok=True)
    links=[]
    for group in dict.fromkeys(row[0] for row in previews):
        items=[row for row in previews if row[0]==group]
        for start in range(0,len(items),16):
            batch=items[start:start+16]
            sheet=Image.new("RGB",(1088,190*((len(batch)+3)//4)),(23,25,29))
            draw=ImageDraw.Draw(sheet)
            for i,(_,stem,name,key) in enumerate(batch):
                x,y=(i%4)*272,(i//4)*190
                with Image.open(folder/(stem+".png")) as im:
                    im.thumbnail((264,149));sheet.paste(im,(x+4,y))
                draw.text((x+4,y+149),name,fill="white",font=font)
                draw.text((x+4,y+167),key,fill="#c2cbd3",font=font)
            page=start//16+1;path=overview/f"{group}-{page}.jpg";sheet.save(path,quality=88)
            links.append(f"[{group} {page}]({path.relative_to(TMP).as_posix()})")
    index[5:5]=["",f"共 {len(used)} 张逐项原图。可先看下列缩略总览，再按表格查看原尺寸截图。",""," · ".join(links),""]
    target=TMP/"第六至九阶段截图索引.md"
    target.write_text("\n".join(index)+"\n")
    print(target,len(used),"verified PNGs")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    build(parser.parse_args().run)
