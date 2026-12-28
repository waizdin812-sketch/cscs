from pack import Pack,Path,sys
import village,buildings,json,market,joinery
from inventory import entries
data,path,out=map(Path,sys.argv[1:4])
out.mkdir()
pack=Pack(data,out)
import fitout
masked=fitout.prepare(pack)
buildings.rebuild(pack)
joinery.additions(pack,entries)
fitout.restore(pack,masked)
market.lettering(pack,Path(sys.argv[5]))
print(pack.report,flush=True)
village.populate(pack,json.loads(path.read_text()))
import roads
pack.aprons=None
if len(sys.argv)>6:
    from driveways import Edges
    pack.aprons=Edges(Path(sys.argv[6]))
    pack.aprons.place(pack)
roads.roads(pack,sys.argv[4],json.loads(path.read_text()))
import craft
craft.abandoned(pack)
pack.write()
