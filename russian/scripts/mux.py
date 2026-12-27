import subprocess,re,sys,os
from concurrent.futures import ThreadPoolExecutor
S='src/'
V=dict(beavers=S+'beavers/beavers/renders/parachuting-beavers.mp4',whale=S+'whale/whale/renders/exploding-whale-detailed.mp4',plane=S+'plane/output/plane_bar.mp4',eggnog=None,**{n:f'video/{n}.mp4' for n in ('emu','wojtek','swiss','marathon','meat','koepenick','tree')})
NM=dict(emu='01-emu-war',wojtek='02-wojtek',swiss='03-swiss-invasion',marathon='04-marathon-54-years',meat='05-meat-rain',koepenick='06-fake-captain',tree='07-christmas-tree',beavers='08-beavers',whale='09-whale',eggnog='10-eggnog-riot',plane='11-plane-bar')
def lu(f):
    r=subprocess.run(['ffmpeg','-i',f,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; r=r[r.rindex('Summary'):]
    return float(re.search(r'I:\s+(-?[\d.]+)',r)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',r)[1])
def go(n):
    a=f'final/{NM[n]}.wav'; x=f'mix/{n}.wav'; g=0
    for _ in range(3):  # -14.5 LUFS like the originals, limiter keeps peaks under -1.2 dB
        subprocess.run(['ffmpeg','-v','error','-y','-i',x,'-af',f'volume={g}dB,aresample=192000,alimiter=limit=.84:level=0:attack=2:release=60,aresample=48000','-ac','2','-ar','48000',a],check=True); L=lu(a); g+=-14.5-L[0]
    v=V[n]; o=''
    if v and os.path.exists(v):
        o=f'final/{NM[n]}-ru.mp4'; subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-i',a,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-metadata:s:a:0','language=rus','-movflags','+faststart','-shortest',o],check=True)
    print(n,L,o,round(os.path.getsize(o)/1e6,1) if o else '')
with ThreadPoolExecutor(2) as ex: list(ex.map(go,sys.argv[1:]))
