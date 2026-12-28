"""Door watch shelter, pass window, suspended eaves and duty-office bays."""
from fittings import *
from ergonomics import Graphite,Alloy,Powder,Black,tube

Navy=(.041,.107,.267)
Blue=(.043,.169,.397)
Pearl=(.653,.69,.704)
Basalt=(.214,.247,.259)
Ochre=(.874,.614,.129)

def watch(curb):
    """Open at the rear, sliding pass window on the street side.
    No extra collision cube in the access lane.
    """
    r=Room()
    g,d=r.fixed,r.close
    g.box(0,Pearl,(0,0,-.057),(1.474,1.432,.235),omit=(-3,))
    for sign in (-1,1):
        for x in (-.655,.655):
            g.box(20,Graphite,(x,sign*.613,1.209),(.092,.092,2.345))
            d.box(9,Alloy,(x,sign*.664,1.203),(.033,.017,2.304))
        # Insulated kick panels protect the operator. The upper lights
        # sit between the side extrusions, not on the outside of a wall.
        for y in [-.317,.307]:g.box(20,Navy,(sign*.645,y,.591),(.072,.608,1.07))
        for h in (.171,1.068,2.216,2.366):g.box(20,Pearl,(sign*.651,0,h),(.102,1.318,.057))
        g.box(20,Graphite,(sign*.637,.061,1.671),(.057,.053,1.157))
        g.face(18,Glass,[(sign*.647,y,z) for y,z in [(-.59,1.071),(.59,1.071),(.59,2.234),(-.59,2.234)]],normal=(sign,0,0))
        g.box(20,Navy,(sign*.329,-.617,.578),(.651,.074,1.057))
        g.box(20,Pearl,(0,sign*.626,2.227),(1.337,.092,.085))
        # An open serving slot at the sill with a steel tray above knee height.
        y=-.596-sign*.017
        x=sign*.288-.062
        for z in (1.181,2.19):g.box(20,Graphite,(x,y,z),(.618,.054,.04))
        for k in (-1,1):g.box(20,Graphite,(x+k*.309,y,1.687),(.028,.058,1.039))
        g.face(18,Glass,[(x+u,y,z) for u,z in [(-.303,1.181),(.303,1.181),(.303,2.201),(-.303,2.201)]],normal=(0,-1,0))
    g.box(9,Alloy,(0,-.584,1.111),(1.39,.348,.052))
    g.box(20,Pearl,(0,-.662,.171),(1.37,.057,.073))
    g.box(20,Navy,(0,.0,2.317),(1.524,1.537,.157))
    g.box(9,Alloy,(0,-.033,2.424),(1.681,1.681,.066))
    g.box(20,Blue,(0,-.074,2.48),(1.764,1.801,.065))
    d.box(12,Paper,(0,-.764,2.219),(.656,.066,.026))
    d.box(6,Ash,(0,-.22,.893),(1.291,.527,.045))
    d.box(26,Black,(.244,-.186,.94),(.353,.256,.047))
    for i in range(4):d.box(3,Paper,(-.309,-.261,.917+i*.007),(.238,.312,.004))
    for i in (0,1):
        z=1.84+i*.123
        d.box(20,Blue,(0,-.649,z),(1.226,.009,.025))
    # A weatherproof camera can swivel below the drip edge.
    d.beam(20,Graphite,(.5,-.56,2.42),(.5,-.627,2.665),.038,.039,(1,0,0))
    tube(d,20,Paper,(.5,-.537,2.671),(.442,-.816,2.595),.069,10)
    tube(d,26,Black,(.442,-.816,2.595),(.436,-.842,2.589),.053,10)
    if curb:
        for s in (-1,1):
            for j in range(5):
                tube(g,20,Ochre if j%2 else Graphite,(s*.573,-.857,j*.126),(s*.573,-.857,(j+1)*.126),.057,10)
    return r

def administration(r,w,z,edge,floor):
    # Reveal between a deep centre frame and the recessed offices to the
    # sides. Upper bays have operable awning lights and draining sills.
    g,d=r.fixed,r.close
    half=w-.559
    pitch=half*.5
    for side in (-1,1):
        u=side*half*.5
        g.box(0,Pearl,(u,edge-.337,z+1.477),(.269,.452,2.927))
        for j in range(2):
            x=side*(.5+j)*pitch
            g.box(20,Navy,(x,edge-.227,z+.437),(pitch-.297,.127,.491))
            g.box(9,Alloy,(x,edge-.33,z+.738),(pitch-.178,.362,.069))
            d.box(20,Graphite,(x,edge-.124,z+1.896),(pitch-.278,.126,.051))
            for s in (-1,1):
                d.box(20,Graphite,(x+s*pitch*.205,edge-.115,z+2.129),(.042,.093,.421))
            # File tables visible through the clerestory at night.
            g.box(6,Ash,(x,edge+1.262,z+.753),(pitch-.27,.726,.048))
            for s in (-1,1):
                g.box(20,Powder,(x+s*(pitch/2-.271),edge+1.287,z+.379),(.059,.524,.735))
            g.box(20,Graphite,(x,edge+1.21,z+.941),(.072,.081,.331))
            g.box(26,Ink,(x,edge+1.232,z+1.108),(.581,.068,.359))
            g.box(3,Pearl,(x,edge+3.524,z+1.462),(pitch,.118,2.931))
        g.box(3,Basalt,(u,edge+1.773,z+1.486),(.144,3.549,2.962))
        # Masonry returns around recessed lateral openings.
    for side in (-1,1):
        x=w*side
        for y in (-2.24,-.332,1.576):
            g.box(20,Basalt,(x+side*.09,y,z+1.594),(.052,.954,1.477))
            for k in (-1,1):
                d.box(20,Alloy,(x+side*.139,y+k*.496,z+1.594),(.166,.062,1.568))
            for k in range(13):
                d.box(20,Graphite,(x+side*.161,y,z+.918+k*.109),(.086,.913,.062),
                      [(.924,0,.382*side),(0,1,0),(-.382*side,0,.924)])
        g.box(0,Pearl,(x+side*.081,.116,z+.061),(.143,6.937,.201))
    # The penthouse's projecting corner and screen shield the radio room.
    if floor==1:
        g.box(20,Navy,(.0,edge-.293,z+2.676),(2*w-1.057,.286,.405))
        d.box(20,Pearl,(0,edge-.445,z+2.521),(2*w-1.076,.038,.046))
    else:
        g.box(0,Pearl,(0.,edge-.381,z+2.642),(2*w-.98,.443,.367))
    g.box(0,Pearl,(0.,edge-.344,z+.09),(2*w-.977,.452,.184))
