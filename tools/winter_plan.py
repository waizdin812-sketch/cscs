"""Render the original height field and proposed districts in a standalone map."""
import base64,io,json
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
v=np.fromfile('/tmp/terrain.bin','f').reshape(-1,3)
x,i=np.unique(v[:,0],return_inverse=True)
z,j=np.unique(v[:,2],return_inverse=True)
h=np.zeros((len(z),len(x)))
h[j,i]=v[:,1]
a,b=np.gradient(h)
c=np.clip(228-h*.76-6*a-5*b,86,247)
im=np.dstack([c-15,c-4,c+6]).astype('uint8')
im[h<-.14]=[49,151,175]
im=Image.fromarray(im).resize((1100,1100))
d=ImageDraw.Draw(im)
plan=json.loads(Path('assets/maps/winter/layout.json').read_text())
for fly,line in plan['roads']:
 d.line([(550+x,550+z) for x,y,z,t in line],fill='#c57c29' if fly else '#536b7d',width=7 if fly else 4)
for x,y,z,k in plan['plots']:
 d.rectangle((542+x,542+z,558+x,558+z),fill='#155849' if k<3 else '#af3540')
buf=io.BytesIO()
im.save(buf,format='PNG')
src=base64.b64encode(buf.getvalue()).decode()
points=[(174,-23,'世贸大厦','十层办公楼，乘电梯或经楼梯前往屋顶。'),(174,19,'雪原学校','三层教室楼，南面连接游泳馆。'),(174,61,'游泳馆','室内浅池、泳道与池边台阶。'),(-456,103,'宫殿','西侧柱廊与三层主楼。'),(-158,111,'河岸贸易中心','优先建设。下层连河岸步道，二层接公交站，上层连桥。让玩家能在室内换到另一种交通方式。'),(356,338,'半山缆车站','用缆车串联山脚、两个急弯和观景台，步行可从检修道返回。'),(-393,-149,'旧机械厂','保留通高车间和屋架步道，加入有时刻表的换班人流。'),(-265,316,'歌剧院与夜市','观众厅、后台和楼顶露台共享广场。傍晚亮灯，散场人群走向车站。'),(478,-320,'雪山气象站','把气象观测、风雪预报和避风休息点结合，沿等高线设置栈道。'),(-143,-333,'水电站','用闸门观察廊、河岸平台、桥墩步梯把高架与河面纵向连起来。')]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>雪原城市分区</title><style>body{background:#102332;color:#e2f0f6;font:16px/1.7 system-ui;margin:4vw}main{display:grid;grid-template-columns:3fr 2fr;gap:3vw}#map{position:relative;align-self:start}img{width:100%;display:block}button{cursor:pointer;background:#224154;color:white;border:0;padding:8px;margin:2px;border-radius:7px}button:hover,.sel{background:#a64b25}#map button{background:#9f3e14;border:2px solid white;position:absolute;transform:translate(-50%,-50%);padding:0;border-radius:50%;width:26px;height:26px}#map button.b{background:#006957}#map button.sel{outline:5px solid #ffdc6e;z-index:2}article{font-size:19px}small{color:#a9d2dc}@media(max-width:780px){main{display:block}}</style><h1>北欧雪原 · 城市分区</h1><p>原地形约 1.1 公里见方，北向朝上。灰线为主路，橙线为高架，方块为新增建筑。外围新海岸和短匝道未绘入底图。点击编号查看详情。</p><main><div id="map"><img src="data:image/png;base64,'''+src+'">'
for k,(x,z,name,msg) in enumerate(points):
 html+=f'<button class="{"b" if k<4 else ""}" style="left:{(550+x)/11}%;top:{(550+z)/11}%" onclick="pick({k})">{k+1}</button>'
html+='</div><section>'
for k,(_,_,name,_) in enumerate(points):
 if k in (0,4):html+='<h3>'+('已建地标' if k==0 else '后续建议 · 尚未建设')+'</h3>'
 html+=f'<button onclick="pick({k})">{k+1}　{name}</button>'
html+='''<article></article></section></main><script>let data='''+json.dumps(points,ensure_ascii=False)+''';function pick(n){document.querySelectorAll('button').forEach((b,i)=>b.classList.toggle('sel',i%data.length===n));let [x,z,t,m]=data[n];document.querySelector('article').innerHTML='<h2>'+t+'</h2><small>X '+x+'　Z '+z+'</small><p>'+m+'</p>'}pick(4)</script>'''
Path('docs/winter_plan.html').write_text(html)
