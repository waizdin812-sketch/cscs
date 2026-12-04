"""Paint the repeatable PBR surfaces for Foundry's doors, walls and roofs."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

OUT = Path(__file__).resolve().parents[2] / "assets/maps/foundry/repaint"
SIZE = 1536
Y, X = np.mgrid[:SIZE, :SIZE].astype(np.float32) / SIZE
RNG = np.random.default_rng(5714)


def noise(columns, rows):
    grid = RNG.random((rows, columns), dtype=np.float32)
    padded = np.pad(grid, ((1, 1), (1, 1)), mode="wrap")
    result = zoom(padded, (SIZE / rows, SIZE / columns), order=1, grid_mode=True, mode="grid-wrap")
    top, left = round(SIZE / rows), round(SIZE / columns)
    return result[top:top+SIZE, left:left+SIZE]


def smooth(lo, hi, value):
    t = np.clip((value-lo)/(hi-lo), 0, 1)
    return t*t*(3-2*t)


def save(name, color, height, roughness, strength):
    color = np.clip(color, 0, 255).astype("uint8")
    dx = (np.roll(height, -1, 1)-np.roll(height, 1, 1))*strength
    dy = (np.roll(height, -1, 0)-np.roll(height, 1, 0))*strength
    normal = np.stack((-dx, dy, np.ones_like(dx)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    Image.fromarray(color).save(OUT/f"{name}_color.jpg", quality=93, subsampling=0)
    Image.fromarray((127.5+normal*127.5).astype("uint8")).save(OUT/f"{name}_normal.png")
    Image.fromarray(np.uint8(np.clip(roughness, 0, 1)*255)).save(OUT/f"{name}_rough.jpg", quality=91)


def timber():
    flow = noise(12, 6)-.5
    pore = noise(390, 64)-.5
    waviness = X + .011*flow
    for kx, ky in [(0.20,.29),(.65,.64),(.87,.18)]:
        distance = np.sqrt((X-kx)**2 + ((Y-ky)*.30)**2)
        waviness += (X-kx)*.26*np.exp(-distance*38)
    grain = np.sin(2*np.pi*(58*waviness + .9*noise(30, 8)))
    fibers = np.sin(2*np.pi*(167*waviness + noise(57, 19)))
    boards = noise(9, 3)-.5
    finish = noise(67, 41)
    flaking = smooth(.67, .82, finish*.72+.28*noise(15,16))
    tone = 12*grain + 5*fibers + 19*pore + 29*boards + 38*flaking
    color = np.array([105,65,40]) + tone[...,None]*np.array([1.2,1,.72])
    height = gaussian_filter(.035*grain+.017*fibers+.030*pore+.055*flaking, .72, mode="wrap")
    save("oak_door", color, height, .47+.30*flaking+.10*finish, 11)


def brick():
    rows, columns = 24, 8
    row = (Y*rows).astype(int)
    stagger = X*columns+(row%2)*.5
    col = stagger.astype(int)%columns
    individual = RNG.random((rows,columns),dtype=np.float32)[row,col]
    u, v = stagger%1, Y*rows%1
    edge = np.minimum(np.minimum(u,1-u)*.87,np.minimum(v,1-v)*.39)
    sand = noise(242,248)
    chip = edge + .015*(noise(106,121)-.5)+.008*(sand-.5)
    face = smooth(.014,.039,chip)
    broad = noise(19,22)
    pits = smooth(.65,.94,noise(350,341)*.72+sand*.28)*face
    staining = noise(5,6)*.7 + noise(38,14)*.30
    brick_rgb = np.array([155,93,67]) + ((individual-.5)*55 + (broad-.5)*27 - pits*31 + (staining-.5)*40)[...,None]
    mortar_rgb = np.array([130,124,109]) + (sand[...,None]-.5)*21
    color = mortar_rgb*(1-face[...,None])+brick_rgb*face[...,None]
    height = .45*face+.049*(sand-.5)-.083*pits
    save("fired_brick", color, height, .78+.13*(1-face)+.08*sand, 6)


def plaster():
    sand = noise(250,259)
    rolls = noise(64,72)
    deposits = noise(15,48)*.40+noise(5,8)*.60
    runnels = noise(19,7)*.76 + noise(92,17)*.24
    cracks = (1-smooth(.002,.013,np.abs(rolls-.49)))*smooth(.65,.83,noise(16,14))
    tone = (sand-.5)*12 + (deposits-.5)*46 - smooth(.63,.87,runnels)*29 - cracks*26
    color = np.array([207,194,168])+tone[...,None]*np.array([.93,1,1.06])
    save("lime_render", color, (sand-.5)*.055+(rolls-.5)*.08-cracks*.035, .73+.21*sand, 9)


def clay():
    row = (Y*12).astype(int)
    x = X*9+(row%2)*.5
    rounding = np.sin(np.pi*(x%1))**.72
    overlap = smooth(0,.14,Y*12%1)
    grit = noise(265,271)
    variation = RNG.random((12,9),dtype=np.float32)[row,(x.astype(int)%9)]
    ridge = rounding*.76+overlap*.24
    discolor = (variation-.5)*46+(noise(22,25)-.5)*35+(grit-.5)*19-30*(1-overlap)
    color = np.array([154,83,56])+discolor[...,None]*np.array([1.1,1,.72])
    save("clay_tile", color, ridge*.54+(grit-.5)*.045, .70+.22*grit, 4)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    timber()
    brick()
    plaster()
    clay()
