import { useLayoutEffect, useMemo, useRef } from "react";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { Easing, interpolate, random, useCurrentFrame } from "remotion";
import { BEAVER, LAND, STAMP } from "./timing";

const W = 1080, H = 1920;
const tex = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
};
const glowTex = () => tex(256, 256, (c) => {
  const g = c.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, "rgba(255,244,205,1)"); g.addColorStop(0.25, "rgba(255,196,92,.65)");
  g.addColorStop(0.6, "rgba(255,130,30,.18)"); g.addColorStop(1, "rgba(255,110,20,0)");
  c.fillStyle = g; c.fillRect(0, 0, 256, 256);
});
const woodTex = (planks: boolean) => tex(512, 512, (c) => {
  c.fillStyle = planks ? "#6b3c1f" : "#a8683a"; c.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 420; i++) {
    const y = random(`wy${i}`) * 512;
    c.strokeStyle = random(`wc${i}`) > 0.5 ? "rgba(50,22,8,.22)" : "rgba(235,165,100,.14)";
    c.lineWidth = 0.6 + random(`wl${i}`) * 2; c.beginPath(); c.moveTo(0, y);
    c.bezierCurveTo(170, y + random(`a${i}`) * 14 - 7, 340, y + random(`b${i}`) * 14 - 7, 512, y); c.stroke();
  }
  c.strokeStyle = "rgba(20,8,2,.85)"; c.lineWidth = planks ? 5 : 16;
  if (planks) for (let y = 0; y <= 512; y += 128) { c.beginPath(); c.moveTo(0, y); c.lineTo(512, y); c.stroke(); }
  else { c.strokeStyle = "rgba(60,26,8,.8)"; c.strokeRect(20, 20, 472, 472); c.lineWidth = 5; c.strokeStyle = "rgba(255,200,140,.45)"; c.strokeRect(36, 36, 440, 440); }
});
const paperTex = () => tex(256, 340, (c) => {
  c.fillStyle = "#f3e6c8"; c.fillRect(0, 0, 256, 340);
  c.strokeStyle = "rgba(70,50,30,.6)"; c.lineWidth = 3;
  for (let y = 40; y < 310; y += 17) {
    if (y > 120 && y < 210) continue;
    c.beginPath(); c.moveTo(26, y); c.lineTo(120 + random(`p${y}`) * 110, y); c.stroke();
  }
  c.fillStyle = "rgba(90,70,50,.45)"; c.fillRect(50, 124, 156, 82);
});
const skyTex = () => tex(512, 1024, (c) => {
  const g = c.createLinearGradient(0, 0, 0, 1024);
  g.addColorStop(0, "#0b2a66"); g.addColorStop(0.45, "#2f86d6"); g.addColorStop(0.75, "#f6b45c"); g.addColorStop(1, "#ffdf98");
  c.fillStyle = g; c.fillRect(0, 0, 512, 1024);
  c.strokeStyle = "#0a1836"; c.lineWidth = 13;
  for (let x = 0; x <= 512; x += 64) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, 1024); c.stroke(); }
  c.lineWidth = 9;
  for (let y = 60; y < 1024; y += 120) { c.beginPath(); c.moveTo(0, y); c.lineTo(512, y); c.stroke(); }
  for (let i = 0; i < 4; i++) { c.beginPath(); c.arc(64 + i * 128, 260, 64, Math.PI, 0); c.stroke(); }
});
const globeTex = () => tex(1024, 512, (c) => {
  c.fillStyle = "#1c4f7a"; c.fillRect(0, 0, 1024, 512); c.fillStyle = "#c69a55";
  for (let i = 0; i < 9; i++) for (let j = 0; j < 26; j++) {
    const x = random(`gx${i}`) * 1024 + (random(`gj${i}${j}`) - 0.5) * 190, y = 90 + random(`gy${i}`) * 330 + (random(`gk${i}${j}`) - 0.5) * 130;
    c.beginPath(); c.ellipse(x, y, 14 + random(`gr${i}${j}`) * 32, 10 + random(`gs${i}${j}`) * 20, j, 0, 7); c.fill();
  }
  c.strokeStyle = "rgba(255,230,170,.35)"; c.lineWidth = 2;
  for (let x = 0; x < 1024; x += 64) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, 512); c.stroke(); }
  for (let y = 0; y < 512; y += 64) { c.beginPath(); c.moveTo(0, y); c.lineTo(1024, y); c.stroke(); }
});

const R = 7.5, ROWS = 17, CH = 0.86, STEP = 0.135, FLOOR = -2.6;
type Cell = { a: number; y: number; open: number; tint: number };
const cells: Cell[] = [];
for (const side of [-1, 1]) for (let k = 0; k < 13; k++) for (let r = 0; r < ROWS; r++) {
  const id = `${side}${k}-${r}`;
  cells.push({ a: side * (0.36 + k * STEP), y: FLOOR + 0.45 + r * CH, open: random(`o${id}`) > 0.85 ? 0.5 + random(`q${id}`) * 0.6 : 0, tint: 0.62 + random(`t${id}`) * 0.5 });
}
const at = (c: Cell, inward: number, dy = 0) => new THREE.Vector3(Math.sin(c.a) * (R - inward), c.y + dy, -Math.cos(c.a) * (R - inward));

const Drawers: React.FC<{ frame: number }> = ({ frame }) => {
  const box = useRef<THREE.InstancedMesh>(null), plate = useRef<THREE.InstancedMesh>(null), knob = useRef<THREE.InstancedMesh>(null);
  const wood = useMemo(() => woodTex(false), []), glow = useMemo(glowTex, []);
  const pop = (c: Cell) => c.open * interpolate(frame, [LAND + (c.y - FLOOR) * 0.7, LAND + 7 + (c.y - FLOOR) * 0.7], [0.25, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2)) });
  useLayoutEffect(() => {
    const o = new THREE.Object3D(), col = new THREE.Color();
    cells.forEach((c, i) => {
      const p = pop(c); o.rotation.set(0, -c.a, 0); o.scale.set(1, 1, 1);
      o.position.copy(at(c, p)); o.updateMatrix(); box.current!.setMatrixAt(i, o.matrix); box.current!.setColorAt(i, col.setScalar(c.tint));
      o.position.copy(at(c, p + 0.62, 0.14)); o.updateMatrix(); plate.current!.setMatrixAt(i, o.matrix);
      o.position.copy(at(c, p + 0.66, -0.13)); o.updateMatrix(); knob.current!.setMatrixAt(i, o.matrix);
    });
    for (const m of [box, plate, knob]) m.current!.instanceMatrix.needsUpdate = true;
    box.current!.instanceColor!.needsUpdate = true;
  });
  const n = cells.length;
  return <>
    <instancedMesh ref={box} args={[undefined, undefined, n]} frustumCulled={false}><boxGeometry args={[0.93, 0.78, 1.2]} /><meshStandardMaterial map={wood} roughness={0.5} metalness={0.08} /></instancedMesh>
    <instancedMesh ref={plate} args={[undefined, undefined, n]} frustumCulled={false}><boxGeometry args={[0.42, 0.2, 0.03]} /><meshStandardMaterial color="#efdcae" roughness={0.7} /></instancedMesh>
    <instancedMesh ref={knob} args={[undefined, undefined, n]} frustumCulled={false}><sphereGeometry args={[0.075, 12, 10]} /><meshStandardMaterial color="#ffc65a" metalness={0.7} roughness={0.25} /></instancedMesh>
    {cells.filter((c) => c.open).map((c, i) => {
      const p = pop(c);
      return <sprite key={i} position={at(c, 0.3 + p, 0.55)} scale={[1.9, 1.7, 1].map((v) => v * (0.5 + 0.6 * p)) as [number, number, number]}>
        <spriteMaterial map={glow} blending={THREE.AdditiveBlending} depthWrite={false} opacity={0.85 + 0.1 * Math.sin(frame * 0.5 + i)} transparent />
      </sprite>;
    })}
  </>;
};

const Papers: React.FC<{ frame: number; n: number; near?: boolean }> = ({ frame, n, near }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const map = useMemo(paperTex, []);
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(0.42, 0.56, 6, 6), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) p.setZ(i, 0.09 * Math.sin(p.getX(i) * 7) + 0.6 * p.getY(i) ** 2);
    g.computeVertexNormals(); return g;
  }, []);
  // time runs faster right after the burst and the stamp
  const t = frame * 0.03 + 0.9 * (1 - Math.exp(-Math.max(0, frame - BEAVER) / 9)) + 0.4 * (1 - Math.exp(-Math.max(0, frame - STAMP) / 7));
  useLayoutEffect(() => {
    const o = new THREE.Object3D();
    for (let i = 0; i < n; i++) {
      const s = (k: string) => random(`${near ? "n" : "f"}${k}${i}`);
      if (near) {
        const burst = interpolate(frame, [BEAVER - 1, BEAVER + 26], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
        const a = s("a") * Math.PI * 2, r = burst * (1.5 + s("r") * 2.6);
        o.position.set(Math.cos(a) * r * 0.9, -0.6 + Math.sin(a) * r * 1.3 - Math.max(0, frame - BEAVER - 12) * 0.011, burst * (1 + s("z") * 3.2));
        o.scale.setScalar(burst > 0 ? 0.75 : 0.0001);
      } else {
        const r = 1.6 + s("r") * 4.2, a = s("a") * Math.PI * 2 + t * (1.5 / Math.sqrt(r));
        o.position.set(Math.cos(a) * r, FLOOR + 0.4 + ((s("y") * 13 + t * (0.7 + s("v"))) % 13), Math.sin(a) * r * 0.8 - 1.5);
        o.scale.setScalar(0.8 + s("s") * 0.5);
      }
      o.rotation.set(s("i") * 6 + t * (2 * s("u") + 0.5), s("j") * 6 + t * 1.4, s("k") * 6 + t);
      o.updateMatrix(); ref.current!.setMatrixAt(i, o.matrix);
    }
    ref.current!.instanceMatrix.needsUpdate = true;
  });
  return <instancedMesh ref={ref} args={[geo, undefined, n]} frustumCulled={false}>
    <meshStandardMaterial map={map} side={THREE.DoubleSide} roughness={0.8} emissive="#ffcf8a" emissiveIntensity={near ? 0.12 : 0.3} />
  </instancedMesh>;
};

const Cam: React.FC<{ frame: number }> = ({ frame }) => {
  const { camera } = useThree();
  const rush = interpolate(frame, [0, LAND + 3], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const kick = Math.max(0, 1 - Math.abs(frame - STAMP - 1) / 5);
  camera.position.set(1.6 * (1 - rush), 0.3 + 4 * (1 - rush), 13.5 - 5 * rush - Math.max(0, frame - LAND) * 0.009 - kick * 0.25);
  camera.lookAt(0, 1.7 + 1.5 * (1 - rush), -4);
  camera.rotateZ((1 - rush) * 0.35);
  camera.updateMatrixWorld();
  return null;
};

const Hall: React.FC<{ frame: number }> = ({ frame }) => {
  const [glow, floor, sky, globe] = useMemo(() => {
    const f = woodTex(true); f.wrapS = f.wrapT = THREE.RepeatWrapping; f.repeat.set(6, 6);
    return [glowTex(), f, skyTex(), globeTex()];
  }, []);
  const flare = 1 + 0.55 * Math.exp(-Math.max(0, frame - BEAVER) / 8) * (frame >= BEAVER ? 1 : 0) + 0.4 * Math.exp(-Math.max(0, frame - STAMP) / 6) * (frame >= STAMP ? 1 : 0);
  const lit = interpolate(frame, [LAND, BEAVER + 3], [0.45, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * flare;
  return <>
    <Cam frame={frame} />
    <fog attach="fog" args={["#122a55", 13, 27]} />
    <hemisphereLight args={["#7fb4ff", "#5a2c10", 1.3]} />
    <pointLight position={[0, 1, -2.5]} color="#ffb04a" intensity={95 * lit} distance={22} decay={1.6} />
    <directionalLight position={[-4, 9, 8]} color="#9cc4ff" intensity={0.9} />
    <mesh position={[0, 5, -9.2]}><planeGeometry args={[9, 18]} /><meshBasicMaterial map={sky} fog={false} /></mesh>
    <mesh position={[0, 5, 0]}><cylinderGeometry args={[R + 0.5, R + 0.5, 18, 48, 1, true, Math.PI + 0.3, Math.PI * 2 - 0.6]} /><meshStandardMaterial color="#1d0e07" side={THREE.BackSide} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, FLOOR, 0]}><planeGeometry args={[40, 40]} /><meshStandardMaterial map={floor} roughness={0.35} metalness={0.15} /></mesh>
    <Drawers frame={frame} />
    <group position={[0, 5.3, -5.2]}>
      <mesh rotation={[0.3, frame * 0.02, 0.2]}><sphereGeometry args={[1.35, 48, 32]} /><meshStandardMaterial map={globe} roughness={0.4} metalness={0.2} emissive="#1c4f7a" emissiveIntensity={0.25} /></mesh>
      {[[1.75, 1.2, 0.015], [2.0, 0.35, -0.02], [2.25, 1.9, 0.012]].map(([r, tilt, w], i) => (
        <mesh key={i} rotation={[tilt, frame * w * 2 + i, 0.3 * i]}><torusGeometry args={[r, 0.065, 12, 90]} /><meshStandardMaterial color="#ffc761" metalness={0.65} roughness={0.25} emissive="#7a4300" emissiveIntensity={0.5} /></mesh>))}
    </group>
    <sprite position={[0, 0.7, -3.5]} scale={[13 * lit, 12 * lit, 1]}><spriteMaterial map={glow} blending={THREE.AdditiveBlending} depthWrite={false} transparent opacity={Math.min(1, 0.85 * lit)} fog={false} /></sprite>
    <Papers frame={frame} n={120} />
  </>;
};

const gl = { antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.15 };
export const ArchiveBack: React.FC = () => {
  const frame = useCurrentFrame();
  return <ThreeCanvas width={W} height={H} camera={{ fov: 52, near: 0.1, far: 60 }} gl={gl}><Hall frame={frame} /></ThreeCanvas>;
};
export const PapersFront: React.FC = () => {
  const frame = useCurrentFrame();
  return <ThreeCanvas width={W} height={H} camera={{ fov: 52, position: [0, 0, 6.5] }} gl={{ ...gl, alpha: true }}>
    <hemisphereLight args={["#fff2d8", "#b06a30", 2.4]} /><directionalLight position={[0, 3, 5]} intensity={1.2} />
    <Papers frame={frame} n={26} near />
  </ThreeCanvas>;
};
