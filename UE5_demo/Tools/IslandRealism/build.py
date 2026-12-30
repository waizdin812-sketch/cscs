"""Build and validate the loose run-time island extension from RidgeData."""
from pathlib import Path
from time import monotonic
import json,sys
import numpy as np
import cv2
from region import Plan,crc,sample
from landform import terrain,scatter
from school import schools
from civic import infill
from approaches import connect
from homesteads import renew
from platforms import metro
from harbour import northport
from bazaars import arcade
from busway import corridor
from motorway import expressway
from terminal import terminal
from medical import hospital
from public_safety import services
from halls import exchanges
from arcades import galleries
from receivers import receivers
from streetscape import lights
import backstreets
import aerodrome,runway,porttown,streetvideo,hangars,junctiontrain,sealink,junction,railsquare
import quayside,passage,seaport,docktown,fishing,stevedore,garrison,coastwalk,coastalrock
import muster,logistics,littoral,reclamation
import southpass,valley,fieldcamp,capepower,thresholds,lostquarter
import museum,gallery,acoustics
import nightferry,cangquan,steam
import blackwater,rottendock,stilts
import feverwood,undercroft,sealedward,clinical,sanatorium
import publicworks,laurel,sprout,silverguillemot,refuge,guild,westair
import beacon,keel,townscape,recovery
import tillages,saltings,windbreak,airview,headwaters
import filterhouse,brine,outfall
import powerstation,weatherpost,sidings
import strait,coastroad,westridge,quayservices,railbank
import recess,gardenflats,precinctlife,entrances,firepost,qiaoxi,bogs
import airmargin,civicfit
import birch,headlands,aquatics,overlook,oldair,heritage,bathgarden,airgarden,airdrive
import moonmarket
import goldcourt
import priory
import skyride
import farmverge
import tracery
import thermal
import baywindows,wildlodges

def waterfront(plan):
    # The original addresses, ferry slips, terminal rails and gate landings
    # are fixed survey points. Fit the new shoreline around those datums.
    aerodrome.hall(plan)
    runway.apron(plan)
    porttown.air(plan)
    streetvideo.towers(plan)
    hangars.aviation(plan)
    junctiontrain.track(plan)
    sealink.connections(plan)
    junction.station(plan)
    railsquare.rail(plan)
    quayside.rebuild(plan)
    passage.ships(plan)
    seaport.terminals(plan)
    docktown.quarters(plan)
    fishing.fishery(plan)
    stevedore.goods(plan)
    garrison.ground(plan)
    coastwalk.vestibules(plan)
    muster.grounds(plan)
    muster.barracks(plan)
    muster.flight(plan)
    coastalrock.shelves(plan)
    logistics.base(plan)
    southpass.roads(plan)
    coastwalk.clearances(plan)
    valley.towns(plan)
    fieldcamp.camp(plan)
    capepower.facility(plan)
    thresholds.apron(plan)
    lostquarter.ruins(plan)
    museum.estate(plan)
    gallery.building(plan)
    nightferry.club(plan)
    nightferry.alcoves(plan)
    cangquan.spa(plan)
    steam.power(plan)
    blackwater.basin(plan)
    bogs.habitat(plan)
    rottendock.route(plan)
    stilts.hamlet(plan)
    feverwood.approach(plan)
    undercroft.maze(plan)
    sealedward.shell(plan)
    clinical.furnished(plan)
    sanatorium.hospital(plan)
    laurel.square(plan)
    sprout.school(plan)
    silverguillemot.street(plan)
    refuge.centre(plan)
    guild.trades(plan)
    westair.link(plan)
    beacon.station(plan)
    keel.yard(plan)
    recovery.depot(plan)
    tillages.cooperative(plan)
    saltings.farm(plan)
    headwaters.reservoir(plan)
    filterhouse.station(plan)
    brine.plant(plan)
    outfall.works(plan)
    powerstation.site(plan)
    weatherpost.yard(plan)
    sidings.terminal(plan)
    strait.crossharbour(plan)
    coastroad.circuit(plan)
    westridge.access(plan)
    quayservices.guide(plan)
    railbank.shelter(plan)
    recess.stadium(plan)
    gardenflats.terraces(plan)
    precinctlife.equip(plan)
    qiaoxi.street(plan)
    firepost.stations(plan)
    entrances.concourses(plan)
    airmargin.complete(plan)
    civicfit.decorate(plan)
    birch.cottage(plan)
    headlands.doors(plan)
    aquatics.baths(plan)
    overlook.trails(plan)
    oldair.apron(plan)
    heritage.visit(plan)
    bathgarden.forecourt(plan)
    airgarden.grounds(plan)
    airdrive.grade(plan)
    moonmarket.square(plan)
    goldcourt.refurbish(plan)
    priory.rebuild(plan)
    skyride.fair(plan)
    farmverge.restore(plan)
    tracery.details(plan)
    thermal.estuary(plan)
    baywindows.halls(plan)
    wildlodges.mount(plan)
    # Resolve every streetlight against the finished terrain and road shoulders.
    lights(plan)
    airview.landmarks(plan)
    townscape.skyline(plan)
    windbreak.groves(plan)
    acoustics.populate(plan)

def validate(plan):
    # Require a connected pedestrian route from the gate to the staff points
    # and to each building's entrance gallery. Navigation never rewrites the
    # transit survey held in Route.bin.
    cost=np.where(plan.nav==255,plan.cost,plan.nav)
    checked=[]
    for i,(title,s) in enumerate(plan.sites):
        if not (i==1 or i>=6):continue
        if not plan.stats['removed.'+title]:continue
        radius=155 if i==1 else 67
        cx,cy=np.int32(s.origin[:2]+1024)
        crop=cost[cy-radius:cy+radius+1,cx-radius:cx+radius+1]
        _,labels=cv2.connectedComponents(np.uint8(crop>0),connectivity=4)
        def reachable(pt):
            x,y=np.floor(np.asarray(pt)[:2]+1024).astype(int)-(cx,cy)+radius
            return labels[y,x]
        gate=reachable(s.xy(0,-103 if i==1 else -13))
        probes=[('旧入口',s.origin[:2])]
        for k,u,v in plan.staff:
            if k==i:probes.extend([('员工',u[:2]),('值勤',v[:2])])
        probes.extend((name,xy) for name,xy in plan.points if np.max(np.abs(s.local(xy)))<(132 if i==1 else 48) and np.linalg.norm(s.local(xy))<=min(np.linalg.norm(o.local(xy)) for _,o in plan.sites))
        for key,point in probes:
            assert gate and reachable(point)==gate,(title,key,point,s.local(point),gate,reachable(point))
        checked.append(dict(site=title,checks=len(probes),triangles_removed=plan.stats['removed.'+title]))
    print('checked',len(checked),sum(k['checks'] for k in checked))
    plan.stats['walk_checks']=sum(k['checks'] for k in checked)
    return checked

def build(data,source,out,font):
    tick=monotonic()
    out.mkdir(parents=True,exist_ok=True)
    plan=Plan(data,source,out,font)
    print('survey %08x %08x'%(crc(plan.orig),crc(plan.raw)),monotonic()-tick)
    terrain(plan)
    plan.prune()
    print('regraded',monotonic()-tick)
    schools(plan)
    print('schools',monotonic()-tick)
    infill(plan)
    connect(plan)
    checks=validate(plan)
    renew(plan)
    receivers(plan,source.parents[1]/'Content/RidgeData/Citizens')
    metro(plan)
    print('railway',monotonic()-tick)
    northport(plan)
    print('northport',monotonic()-tick)
    arcade(plan)
    corridor(plan)
    terminal(plan)
    services(plan)
    hospital(plan)
    exchanges(plan)
    galleries(plan)
    print('B1',monotonic()-tick)
    expressway(plan)
    print('expressway',monotonic()-tick)
    backstreets.district(plan)
    print('frontages',monotonic()-tick)
    waterfront(plan)
    littoral.streets(plan)
    headlands.clear_thresholds(plan)
    publicworks.certify(plan)
    porttown.writewalks(plan)
    reclamation.fill(plan)
    scatter(plan)
    plan.save()
    report=dict(validation=checks,stats=dict(plan.stats),boards=list(plan.atlas.keys),survey=[crc(plan.orig),crc(plan.raw)])
    (out.parent/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=int))
    print('time',monotonic()-tick)

if __name__=='__main__':build(*map(Path,sys.argv[1:]))
