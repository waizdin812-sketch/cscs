import json,networkx as nx
from pathlib import Path
from collections import Counter
nodes=json.loads(Path('/tmp/winter_nodes.json').read_text())
graph=nx.Graph()
for i,tag,x,y,z,links in nodes:
    graph.add_node(i)
    graph.add_edges_from((i,n) for n in links)
components=sorted(nx.connected_components(graph),key=len,reverse=True)
print(len(nodes),list(map(len,components[:12])))
main=components[0]
rows=[]
for i,tag,x,y,z,links in nodes:
    if i not in main: continue
    x,y,z=map(lambda f:round(f,3),(x,y,z))
    rows.append([i,4 if tag==2 else 0,x-.5,z-.5,x+.5,z+.5,y,y,y,y,links])
print('main',Counter(nodes[i][1] for i in main),'high',sum(nodes[i][3]>20 for i in main))
plan=json.loads(Path('assets/maps/winter/layout.json').read_text())
for style in range(7):
    plots=[r for r in plan['plots'] if r[3]==style]
    count=sum(any(abs(nodes[i][2]-x)<6 and abs(nodes[i][4]-z)<7 and nodes[i][3]>y+[2,3,6,3,10,3,1][style]*3.6-.2 for i in main if nodes[i][1]==1) for x,y,z,_ in plots)
    print('roofs',style,count,len(plots))
Path('assets/maps/winter_routes.json').write_text(json.dumps(rows,separators=(',',':')))
