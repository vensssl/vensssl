// Draws the film. Every frame is a pure function of the timeline time (hf-seek), so frames can render in any order.
import { THREE } from "../../beavers/assets/kit.js";
const { SCENES } = await import(new URLSearchParams(location.search).get("scenes") || "./scenes1.js");

const W = 1920, H = 1080, canvas = document.getElementById("film");
const Q = new URLSearchParams(location.search), S = Number(Q.get("s") || 1), w = Math.round(W * S), h = Math.round(H * S);
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(w, h, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.NoToneMapping;

const rt = (x, y, o = {}) => new THREE.WebGLRenderTarget(x, y, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o });
const main = rt(w, h, { samples: 4 }); main.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
const half = [rt(w >> 1, h >> 1), rt(w >> 1, h >> 1)], ao = rt(w >> 1, h >> 1), bl = [rt(w >> 3, h >> 3), rt(w >> 3, h >> 3)];
const ortho = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(); qs.add(quad); quad.frustumCulled = false;
const U = { tC: { value: null }, tD: { value: main.depthTexture }, tB: { value: null }, tA: { value: null }, tG: { value: null }, near: { value: 0.1 }, far: { value: 1 }, px: { value: new THREE.Vector2(1 / w, 1 / h) }, focus: { value: 5 }, ap: { value: 1 }, dir: { value: new THREE.Vector2() }, tanF: { value: new THREE.Vector2() }, fade: { value: 0 }, warm: { value: 1 }, expo: { value: 1 } };
const head = `varying vec2 v; uniform sampler2D tC,tD,tB,tA,tG; uniform float near,far,focus,ap,fade,warm,expo; uniform vec2 px,dir,tanF;
float lin(vec2 u){ float z=texture2D(tD,u).x*2.-1.; return 2.*near*far/(far+near-z*(far-near)); }
float coc(float d){ return clamp(ap*(1.-focus/max(d,.01))*(d<focus?-.7:1.),0.,1.); }
vec3 sane(vec3 c){ return clamp(c,0.,20.); }`;
const pass = (f) => new THREE.ShaderMaterial({ uniforms: U, depthTest: false, depthWrite: false, vertexShader: "varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }", fragmentShader: head + f });
const P = {
  // blur that keeps the sharp subject from leaking into the background
  dof: pass(`void main(){ float cd=lin(v); vec3 s=sane(texture2D(tC,v).rgb); float n=1.; float c0=coc(cd);
    for(int i=1;i<22;i++){ float a=float(i)*2.39996, r=sqrt(float(i)/22.)*26.*max(c0,.12); vec2 u=v+vec2(cos(a),sin(a))*r*px*(1080./(1./px.x>540.?1080.:1080.)); float d=lin(u), k=coc(d)>.06||d>cd?1.:.04; k*=mix(.15,1.,coc(d)); s+=sane(texture2D(tC,u).rgb)*k; n+=k; }
    gl_FragColor=vec4(s/n,1.); }`),
  ao: pass(`vec3 pos(vec2 u){ float d=lin(u); return vec3((u*2.-1.)*tanF*d,-d); }
    void main(){ vec3 p=pos(v); if(p.z<-120.){gl_FragColor=vec4(1.);return;} vec3 n=normalize(cross(dFdx(p),dFdy(p))); float o=0.; float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283; float R=.32;
    for(int i=0;i<12;i++){ float a=float(i)*2.39996+j, r=(float(i)+.5)/12.; vec2 u=v+vec2(cos(a),sin(a))*r*R/(-p.z)/tanF*.5; vec3 q=pos(u)-p; float l=length(q); o+=max(0.,dot(q/max(l,1e-4),n)-.12)*smoothstep(R*1.6,0.,l); }
    gl_FragColor=vec4(vec3(clamp(1.-o/12.*2.6,0.,1.)),1.); }`),
  bright: pass(`void main(){ vec3 c=vec3(0.); for(int i=0;i<16;i++){ vec2 o=(vec2(float(i%4),float(i/4))-1.5)*2.; c+=sane(texture2D(tC,v+o*px).rgb); } c/=16.; float l=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*smoothstep(.85,2.2,l),1.); }`),
  blur: pass(`void main(){ vec3 c=vec3(0.); float n=0.; for(int i=-7;i<=7;i++){ float k=exp(-float(i*i)/22.); c+=texture2D(tC,v+dir*float(i)).rgb*k; n+=k; } gl_FragColor=vec4(c/n,1.); }`),
  out: pass(`vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
    void main(){ float d=lin(v), k=smoothstep(.04,.3,coc(d)); float a=0.; for(int i=0;i<9;i++) a+=texture2D(tA,v+(vec2(float(i%3),float(i/3))-1.)*px*3.).r; a/=9.;
    vec3 c=mix(sane(texture2D(tC,v).rgb),texture2D(tB,v).rgb,k); c*=mix(vec3(.5,.42,.46),vec3(1.),mix(a,1.,k*.6)); c+=texture2D(tG,v).rgb*.5; c*=expo;
    c=aces(c*.92); c=pow(c,vec3(1./2.2)); float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.05); c=mix(c,c*c*(3.-2.*c),.22); c*=mix(vec3(1.),vec3(1.035,1.,.955),warm);
    vec2 q=v-.5; c*=1.-dot(q,q)*.42; gl_FragColor=vec4(c*(1.-fade),1.); }`),
};
const run = (m, to) => { quad.material = m; renderer.setRenderTarget(to); renderer.render(qs, ortho); };

const built = new Map(), pix = new Uint8Array(4);
function sceneAt(t) { let i = SCENES.findIndex((s) => t < s.end); return i < 0 ? SCENES.length - 1 : i; }
async function get(i) {
  if (built.has(i)) return built.get(i);
  const s = SCENES[i].build(renderer); s.camera.aspect = W / H;
  await renderer.compileAsync(s.scene, s.camera); built.set(i, s); return s;
}
let shown = null;
async function draw(t) {
  if (t === shown) return; shown = null;
  const i = sceneAt(t), s = await get(i), c = s.camera; s.focus = null; s.ap = 1; s.expo = 1; s.warm = 1; s.shift = 0;
  s.update(t - SCENES[i].start, t); for (const f of s.after || []) f(t - SCENES[i].start, t); 
  c.setViewOffset(W, H, s.shiftX || 0, s.shift, W, H); c.updateMatrixWorld();
  U.near.value = c.near; U.far.value = c.far; const th = Math.tan((c.fov * Math.PI) / 360); U.tanF.value.set(th * c.aspect, th);
  U.focus.value = s.focus ?? 5; U.ap.value = s.ap; U.expo.value = s.expo; U.warm.value = s.warm;
  renderer.setRenderTarget(main); renderer.render(s.scene, c);
  U.tC.value = main.texture; run(P.dof, half[0]); run(P.ao, ao); run(P.bright, bl[0]);
  for (let k = 0; k < 2; k++) { U.tC.value = bl[0].texture; U.dir.value.set((1 + k) / bl[0].width, 0); run(P.blur, bl[1]); U.tC.value = bl[1].texture; U.dir.value.set(0, (1 + k) / bl[0].height); run(P.blur, bl[0]); }
  U.tC.value = main.texture; U.tB.value = half[0].texture; U.tA.value = ao.texture; U.tG.value = bl[0].texture; run(P.out, null);
  const gl = renderer.getContext(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pix);
  shown = t;
}
const ready = (async () => { await document.fonts.load('40px "Archivo Black"'); const first = Number(Q.get("t") ?? 0); await draw(first); shown = null; await draw(first); })();
window.__hf = window.__hf || {}; (window.__hf.buildReady = window.__hf.buildReady || {}).film = ready;
let queue = ready;
window.addEventListener("hf-seek", (e) => { const { time } = e.detail; queue = queue.catch(() => {}).then(() => draw(time)); e.detail.waitUntil?.(queue); });
const { clashes } = await import("./people.js");
async function check(t) { const i = sceneAt(t), s = await get(i); s.update(t - SCENES[i].start, t); s.scene.updateMatrixWorld(true); return clashes(s.scene, s.things || []); }
window.__film = { draw, ready, check };
