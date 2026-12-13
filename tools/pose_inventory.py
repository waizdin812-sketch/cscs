"""List all Studio v10 player sequences and ordered bone hierarchies."""
import csv
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import struct

project = Path(__file__).resolve().parents[1]
out = project/'docs'
out.mkdir(exist_ok=True)
roles = json.loads((project/'assets/catalog.json').read_text())['roles']
groups = defaultdict(list)
rows = []
models = []
empty = []

def category(label):
    key = label.lower()
    if 'shoot_grenade' in key or 'shoot_shieldgren' in key: return '投掷'
    if 'emotion' in key: return '表情'
    if 'placeholder' in key or key == 'so_am_i': return '占位'
    if key in 'death1 death2 death3 head gutshot left back right forward crouch_die'.split() or 'die' in key or 'death' in key:
        return '死亡'
    for token, kind in [('flinch','受击'),('idle','待机'),('throw','投掷'),('grenade','手雷'),
                        ('aim','瞄准'),('shoot','攻击'),('reload','换弹'),('walk','行走'),('run','跑动'),
                        ('jump','跳跃'),('swim','游泳'),('water','游泳'),('dummy','占位')]:
        if token in key:
            return kind
    return '其他'

for path in sorted((project.parent/'cstrike/models/player').glob('*/*.mdl')):
    data = path.read_bytes()
    assert data[:8] == b'IDST\x0a\0\0\0'
    def name(offset):
        return data[offset:offset+32].split(b'\0')[0].decode('cp949','replace')
    def number(offset):
        return struct.unpack_from('<i',data,offset)[0]
    count, start = number(164), number(168)
    if not count:
        empty.append(path.name)
        continue
    bones = [(name(i),number(i+32)) for i in range(number(144), number(144)+112*number(140),112)]
    rig = hashlib.sha256(repr(bones).encode()).hexdigest()[:10]
    role = path.stem
    sex = {'male':'男','female':'女'}.get(roles.get(role,{}).get('sex'),'未标注')
    groups[rig].append(role)
    models.append([role,sex,len(bones),rig,count])
    for index in range(count):
        i = start + 176*index
        label = name(i)
        rows.append([role,sex,rig,index,label,category(label),number(i+56),
                     round(struct.unpack_from('<f',data,i+32)[0],3),number(i+120),number(i+36)&1,number(i+40)])

def write(file,header,values):
    with (out/file).open('w',encoding='utf-8-sig',newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(header.split())
        writer.writerows(values)

write('sequences.csv','角色 性别 骨架 序号 动作 分类 帧数 FPS 混合数 循环 Activity',rows)
write('models.csv','角色 性别 骨数 骨架 序列数',models)
labels = Counter(r[4] for r in rows)
lines = ['# 旧版角色动作统计','',
         f'扫描 {len(models)+len(empty)} 个 MDL，含动作的模型共 {len(models)} 个，合计 {len(rows)} 条序列、{len(labels)} 个区分大小写的动作名、{len(groups)} 组有序骨架。',
         '', '无序列的配套文件包括 '+ '、'.join(empty)+'。','',
         '| 性别 | 模型 | 序列 | 不重复名称 |','|---|---:|---:|---:|']
for sex in ['男','女','未标注']:
    subset = [r for r in rows if r[1]==sex]
    lines.append(f'| {sex} | {sum(m[1]==sex for m in models)} | {len(subset)} | {len(set(r[4] for r in subset))} |')
lines.extend(['','## 骨架分组',''])
for rig,members in groups.items():
    lines.append(f'- `{rig}` 共 {len(members)} 个，包括 '+ '、'.join(members))
lines.extend(['','## 各类动作','', '| 分类 | 序列数 | 名称数 |','|---|---:|---:|'])
for kind,n in Counter(r[5] for r in rows).most_common():
    lines.append(f'| {kind} | {n} | {sum(category(k)==kind for k in labels)} |')
lines.extend(['','## 完整名称表','', '| 分类 | 动作 | 男 | 女 | 未标注 |','|---|---|---:|---:|---:|'])
counts = Counter((r[4],r[1]) for r in rows)
for key in sorted(labels,key=lambda k:(category(k),k)):
    lines.append(f'| {category(key)} | `{key}` | '+ ' | '.join(str(counts[key,s]) for s in ['男','女','未标注'])+' |')
(out/'pose_counts.md').write_text('\n'.join(lines)+'\n')
