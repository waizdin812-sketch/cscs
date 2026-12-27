from pathlib import Path
import sys,json,numpy as np,csv
root,out=map(Path,sys.argv[1:])
names="""鹭溪村 瓦埠村 南风渡 雪松里 西汀村 竹梢村 桥西村 石鲸湾 潮落村 榆钱巷
杏茶村 白帆渡 芦花村 东篱村 涧口村 北岬村 栖鹤庄 石匠村 鹿铃沟 望海屯
盐田村 胡桃里 雾杉村 石堤西村 蓝礁村 渔灯村 云脊村 枫陂村 星砂村 棉坊里 白鸥村
陶溪村 灯塔坡 番薯塘 苍松坳 红土窑村 南园社 霜叶坪 旧船湾 渡鸦岭 黄藤坞
滨河村 小石浦 藤桥村 沙洲里 细柳村 海角屯 桃源庄 风车湾 蚌壳村 新碾坊 稻香村 乌桕村""".split()
assert len(names)==len(set(names))==53
rows=list(csv.DictReader((root/'parcels.tsv').open(),delimiter='\t'))
grid=np.fromfile(root/'Route.bin',dtype='u1').reshape(4096,4096)
with (out/'VillageNames.inl').open('w') as f,(out/'villages.tsv').open('w') as t:
    print('地名','横坐标（米）','纵坐标（米）','建筑数',sep='\t',file=t)
    for i,n in enumerate(names,1):
        village=[r for r in rows if int(r['town'])==i]
        x,y,c,s,door=[float(village[0][k]) for k in ('x','y','c','s','door')]
        x=round(x+c*door+s*6.7);y=round(y+s*door-c*6.7)
        assert grid[y+1024,x+1024]!=0,(n,x,y)
        print('{%d,%d,TEXT("%s")},'%(x,y,n),file=f)
        print(n,x,y,len(village),sep='\t',file=t)
for x,y in [(-460,1322),(2834,692)]:assert grid[y+1024,x+1024]
print('walkable labels',len(names)+2)
