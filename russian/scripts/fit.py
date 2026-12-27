import json,re,subprocess,os,sys,numpy as np,soundfile as sf
R='/root/.claude/projects/-home-user-vensssl/eedb49c4-1073-5c0d-bbb6-f3cd55357de8/tool-results/mcp-Elevenlabs_MCP-creative_get_flow_run_status-pzikvbqffnhp.txt'
d=json.load(open(R)); print(d['status_counts']); SR=48000
L={};k=None
for l in open('lines.txt'):
    l=l.rstrip('\n')
    if l.startswith('## '): k=l[3:];L[k]=[];E={} if len(L)==1 else E
    elif l.startswith('END'): E[k]=float(l.split('|')[1])
    elif l: a,b=l.split('|');L[k].append((float(a),b))
urls={g['generation_id']:g['fallback_download_url'] for g in d['generation_links']}
key=lambda s:re.sub(r'\W','',s)
M={}
for m in d['media']:
    p=key(m['prompt'])
    n='fix' if p.startswith('Стоялажара') else next((k for k,v in L.items() if p.startswith(key(v[0][1])) ),'shout'); M[n]=m
    f=f'tts/{n}.mp3'
    if not os.path.exists(f): subprocess.run(['curl','-sf','--retry','2','-o',f,urls[m['generation_id']]],check=True)
print(sorted(M)); json.dump({k:m['words'] for k,m in M.items()},open('tts/words.json','w'),ensure_ascii=False)
def load(f,sr=SR): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
def tempo(x,r):
    if r<=1.005: return x
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'rubberband=tempo={r}:formant=preserved' if RB else f'atempo={r}','-ar',str(SR),'-f','f32le','-'],input=x.tobytes(),capture_output=True,check=True).stdout,np.float32).copy()
RB='rubberband' in subprocess.run(['ffmpeg','-v','error','-filters'],capture_output=True,text=True).stdout; print('rubberband',RB)
res={}
FIX={'Стояла жара.':'Стояла жуткая жара.','Половина не добежала.':'Половина бегунов не добежала.','От стыда он никому не сказал и уехал домой.':'Ему было так стыдно, что он никому не сказал и просто уехал домой.','Швеция объявила его пропавшим.':'Швеция объявила его пропавшим без вести.','И он числился в розыске полвека.':'И он числился пропавшим пятьдесят лет.'}
fx=load('tts/fix.mp3'); FW=[w for w in M['fix']['words'] if w['type']=='word']; fs={}; i=0
for t in FIX: c=len(t.split()); fs[t]=(FW[i-1]['end'] if i else 0,FW[i:i+c],FW[i+c]['start'] if i+c<len(FW) else len(fx)/SR); i+=c
for n,lines in L.items():
    W=[w for w in M[n]['words'] if w['type']=='word']; x=load(f'tts/{n}.mp3'); i=0; segs=[]
    for at,t in lines:
        if t in FIX:
            i+=len(FIX[t].split()); segs.append((at,t,'fix')); continue
        c=len(t.split()); ws=W[i:i+c]; assert key(''.join(w['text'] for w in ws))==key(t),(n,t,[w['text'] for w in ws]); segs.append((at,t,ws)); i+=c
    assert i==len(W),n
    N=int((E[n]+3)*SR); vo=np.zeros(N,np.float32); out=[]; cur=0
    for j,(at,t,ws) in enumerate(segs):
        src=x
        if ws=='fix': src=fx; prev,ws,nxt=fs[t]
        else:
            k0=W.index(ws[0]); k1=W.index(ws[-1]); prev=W[k0-1]['end'] if k0 else 0; nxt=W[k1+1]['start'] if k1+1<len(W) else len(x)/SR
        s=max(prev,ws[0]['start']-.05) if prev else 0; e=min(ws[-1]['end']+.14,max(ws[-1]['end'],nxt-.02)); 
        y=src[int(s*SR):int(e*SR)].copy()
        # trim trailing silence
        env=np.convolve(np.abs(y),np.ones(480)/480,'same'); g=np.where(env>.004)[0]; y=y[:min(len(y),g[-1]+int(.05*SR))]
        start=max(at-.03,cur); end=(segs[j+1][0]-.07) if j+1<len(segs) else E[n]
        dur=len(y)/SR; r=min(1.22,max(1,dur/max(.2,end-start))); y=tempo(y,r)
        f=int(.006*SR); y[:f]*=np.linspace(0,1,f); f=int(.03*SR); y[-f:]*=np.linspace(1,0,f)
        a=int(start*SR); y=y[:N-a]; vo[a:a+len(y)]+=y; cur=start+len(y)/SR+.04
        out.append(dict(at=at,start=round(start,3),end=round(start+len(y)/SR,3),tempo=round(r,3),text=t,words=[dict(t=w['text'],s=round(start+(w['start']-s)/r,3),e=round(start+(w['end']-s)/r,3)) for w in ws]))
        late=start-(at-.03)
        if r>1.1 or late>.1: print(f'{n:10} {at:6.2f} tempo {r:.2f} late {late:.2f} {t}')
    print(n,'ends',out[-1]['end'],'limit',E[n]); sf.write(f'out/{n}_vo.wav',vo,SR); json.dump(out,open(f'out/{n}.json','w'),ensure_ascii=False,indent=1)
