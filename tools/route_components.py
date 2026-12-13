"""Identify the main reversible component of each legacy NAV."""
import json
from pathlib import Path
import networkx as nx

maps = Path('assets/maps')
blocked = {}
for source in sorted(maps.glob('*_routes.json')):
    rows = json.loads(source.read_text())
    g = nx.DiGraph()
    for row in rows:
        g.add_node(row[0])
        g.add_edges_from((row[0], n) for n in row[10])
    main = max(nx.strongly_connected_components(g), key=len)
    blocked[source.stem] = sorted(set(g) - main)
(maps/'isolated.json').write_text(json.dumps(blocked))
