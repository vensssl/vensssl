import re,subprocess,os,sys,shutil,json
from concurrent.futures import ThreadPoolExecutor
B=os.getcwd(); S=B+'/src'; vo=lambda n:f'{B}/out/{n}_vo.wav'
def run(code,cwd,name):
    p=f'{cwd}/_ru_{name}.py'; open(p,'w').write(code); r=subprocess.run([sys.executable,os.path.basename(p)]+(['--music','raw/jazz11.mp3'] if name=='plane' else []),cwd=cwd,capture_output=True,text=True)
    if r.returncode: print(name,'FAIL',r.stderr[-900:]); return
    print(name,'mixed')
LV="\nimport soundfile as _sf\n_v=_sf.read('%s')[0]\n"
def remotion(n):
    d=f'{S}/{n}/{n}'; c=open(d+'/build_audio.py').read()
    c=re.sub(r"(?m)^vo\[.*$|(?<=vo = np\.zeros\(N\)); vo\[.*$","",c)
    i=c.index('vo = np.zeros(N)')+len('vo = np.zeros(N)')
    # match the loudness of the original narration so the effects keep their balance
    c=c[:i]+LV%vo(n)+"_v=_v[:N]; _r=lambda a:np.sqrt((a[np.abs(a)>.02]**2).mean()); vo[:len(_v)]=_v*_r(vo_clip)/_r(_v)\n"+c[i:]
    c=re.sub(r"OUT = '.*'",f"OUT = '{B}/mix/{n}_d'",c); os.makedirs(f'{B}/mix/{n}_d',exist_ok=True); run(c,d,n); shutil.copy(f'{B}/mix/{n}_d/audio.wav',f'{B}/mix/{n}.wav')
def marathon(n):
    d=f'{S}/marathon/absurd'; c=open(d+'/build_audio.py').read()
    a="for st, a in clips: i = int(st*SR); vo[i:i+len(a)] += a"; assert a in c
    c=c.replace(a,"_e=np.concatenate([a for _,a in clips])"+LV%vo(n)+"_v=_v[:N]; _r=lambda a:np.sqrt((a[np.abs(a)>.02]**2).mean()); vo[:len(_v)]=_v*_r(_e)/_r(_v)")
    c=c.replace("../public/absurd-01",f"{B}/mix/marathon_d"); run(c,d,n); shutil.copy(f'{B}/mix/marathon_d/audio.wav',f'{B}/mix/{n}.wav')
def rms(f):
    r=subprocess.run(['ffmpeg','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
def html(n,d):
    d=f'{S}/{n}/{d}'; h=open(d+'/index.html').read(); D=float(re.search(r'data-duration="([\d.]+)"',h).group(1)); ins=[];f=[];i=0
    g=10**((rms(d+'/assets/vo.mp3')-rms(vo(n)))/20)
    for t in re.findall(r'<audio [^>]*>',h):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',t)); isv=a['src'].endswith('vo.mp3'); st=0 if isv else float(a['data-start']); v=g if isv else float(a.get('data-volume',1))
        ins+=['-i',vo(n) if isv else f"{d}/{a['src']}"]; c=f'[{i}]aresample=48000,aformat=channel_layouts=stereo'
        L=float(a.get('data-duration',0)) if not isv else 0
        if not L: L=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',ins[-1]],capture_output=True,text=True).stdout)
        c+=f',atrim=0:{L}'
        if a.get('data-fade-in'): c+=f",afade=t=in:d={a['data-fade-in']}"
        if a.get('data-fade-out') and not isv: c+=f",afade=t=out:st={L-float(a['data-fade-out'])}:d={a['data-fade-out']}"
        f.append(c+f',volume={v},adelay={int(st*1000)}:all=1[a{i}]'); i+=1
    fc=';'.join(f)+';'+''.join(f'[a{k}]' for k in range(i))+f'amix=inputs={i}:normalize=0:duration=longest,apad,atrim=0:{D},alimiter=limit=.89:level=0[o]'
    r=subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ar','48000',f'{B}/mix/{n}.wav'],capture_output=True,text=True); print(n,D,'mixed' if not r.returncode else r.stderr[-600:])
def whale(n):
    d=f'{S}/whale'; 
    if not os.path.exists(d+'/beavers'): os.symlink(f'{S}/beavers/beavers',d+'/beavers')
    g=10**((rms(d+'/whale/assets/audio/whale.mp3')-rms(vo(n)))/20)
    subprocess.run(['ffmpeg','-v','error','-y','-i',vo(n),'-af',f'volume={g}',d+'/whale/assets/audio/whale_ru.wav'],check=True)
    c=open(d+'/whale/scripts/mix.py').read().replace('"whale.mp3"','"whale_ru.wav"').replace('sys.argv[1]',f'"{B}/mix/whale.wav"'); run(c,d+'/whale/scripts',n)
def blender(n):
    d=f'{S}/{n}/{n}/audio'; c=open(d+'/mix.py').read(); c=c.replace('"mix.wav"',f'"{B}/mix/{n}.wav"').replace('open("words.json", "w")','open("/dev/null", "w")')
    R="_r=lambda a:np.sqrt((a[np.abs(a)>.02]**2).mean()); _v=_v[:N]; _g=_r(V[:,0])/_r(_v); V[:]=0; V[:len(_v)]=(_v*_g)[:,None]\n"
    if n=='eggnog':
        k='SH = 17.05; sh = load("shout")'; assert k in c
        c=c.replace(k,LV%vo(n)+R+'SH = 17.05; sh = load("../../../../../tts/shout")'); c=c.replace('sh[2000:-9000]','sh[np.abs(sh[:,0])>.02]')
    else:
        k='# ---- synthesised effects'; assert k in c; c=c.replace(k,LV%vo(n)+R)
    run(c,d,n)
J=[(remotion,'emu'),(remotion,'wojtek'),(remotion,'swiss'),(marathon,'marathon'),(whale,'whale'),(blender,'eggnog'),(blender,'plane')]
with ThreadPoolExecutor(4) as ex:
    fs=[ex.submit(f,n) for f,n in J]+[ex.submit(html,n,d) for n,d in (('meat','meat-rain'),('koepenick','koepenick'),('tree','christmas-tree'),('beavers','beavers'))]
    for f in fs:
        try: f.result()
        except Exception as e: print('ERR',repr(e)[:500])
