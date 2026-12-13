"""After tools/survival_routes.gd, retain only mutually reachable streets."""
import json
from pathlib import Path
import networkx as nx

rows = json.loads(Path('/tmp/foundry_grid.json').read_text())
graph = nx.DiGraph()
for row in rows:
    graph.add_edges_from((row[0], neighbor) for neighbor in row[10])
connected = max(nx.strongly_connected_components(graph), key=len)
print(len(connected))
rows = [r for r in rows if r[0] in connected]
for row in rows:
    row[10] = [n for n in row[10] if n in connected]
Path('assets/maps/foundry_outdoor.json').write_text(json.dumps(rows,separators=(',',':')))
