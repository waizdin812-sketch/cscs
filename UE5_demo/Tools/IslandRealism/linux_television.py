"""Compact Linux streams for UE installations without H.264 decoding.
Windows keeps the original H.264 MP4 package. Both sets share the same
playlist, aspect-ratio data, part boundaries, and source attribution.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from broadcast import Path,probe,video,ff,sha,sound,duration,MAX_ASSET_BYTES

def convert(args):
    src,folder,cache=args
    filename=src.stem+'.webm'
    dest=folder/filename
    info=probe(src)
    v=video(info)
    ratio=min(1.,640/max(v['width'],v['height']),360/min(v['width'],v['height']))
    w,h=[round(v[n]*ratio/2)*2 for n in ('width','height')]
    reused=False
    if cache:
        # Preserve verified encodes when the catalogue grows, not simply
        # when a later show is assigned a similar filename.
        file,reference=cache/filename,cache.parent/'hashes'/filename
        if file.is_file() and reference.is_file() and reference.read_text().strip()==sha(src):
            import shutil
            shutil.copyfile(file,dest)
            reused=True
    if not reused:
        ff('-i',src,'-map','0:v:0','-map','0:a:0?','-sn','-dn','-map_metadata','-1','-map_chapters','-1',
           '-vf',f'scale={w}:{h}:flags=lanczos,setsar=1','-fpsmax','24','-c:v','libvpx-vp9',
           '-threads','3','-row-mt','1','-cpu-used','5','-g','48','-crf','33','-b:v','455k',
           '-maxrate','754k','-bufsize','1600k','-pix_fmt','yuv420p','-c:a','libopus','-b:a','72k',
           '-ar','48000','-ac','2',dest)
    new=probe(dest)
    assert 0<dest.stat().st_size<MAX_ASSET_BYTES
    assert video(new)['codec_name']=='vp9' and sound(new)==sound(info)
    assert abs(duration(new)-duration(info))<.21,(src,duration(new),duration(info))
    ff('-i',dest,'-f','null','-')
    (folder.parent/'hashes'/filename).write_text(sha(src)+'\n')
    return [dest.name,dest.stat().st_size,duration(new),sha(dest),int(reused)]

def proxies(folder,out,cache=None):
    out.mkdir()
    (out.parent/'hashes').mkdir()
    entries=[r.split('\t') for r in (folder/'Programme.tsv').read_text().splitlines()]
    sources=[folder/a[0] for a in entries]
    assert all(f.suffix=='.mp4' and f.parent==folder and f.is_file()for f in sources)
    results=[]
    with ThreadPoolExecutor(6)as pool:
        for i,r in enumerate(pool.map(convert,[(f,out,cache)for f in sources])):
            results.append(r)
            if i%12==0:print('converted',i+1,len(sources),r[0])
    print('verified',len(results),'bytes',sum(r[1]for r in results),'largest',max(r[1]for r in results),'reused',sum(r[4]for r in results))
    with (out.parent/'Linux.tsv').open('w')as stream:
        for r in results:print(*r,sep='\t',file=stream)
if __name__=='__main__':proxies(*map(Path,sys.argv[1:]))
