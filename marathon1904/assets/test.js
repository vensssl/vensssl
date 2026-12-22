import { THREE } from "../../beavers/assets/kit.js"; import { stage, meadow } from "../../beavers/assets/props.js"; import { makePerson, makeLady, HICKS, LORZ, FELIX, FIELD } from "./people.js";
export const SCENES = [{ start: 0, end: 99, build(R) { const s = stage(R, { sun: [-4, 6, 6], ext: 6, target: [0, 1, 0], fov: 30 }); meadow(s.scene, { R: 6, grass: 9000 });
  const L = [HICKS, LORZ, FELIX, FIELD[0], FIELD[2], { top: "suit", topC: "#3b3a42", bot: "trousers", botC: "#3b3a42", hat: "bowler", stache: 1.4 }].map((o) => makePerson(o)); L.push(makeLady());
  s.scene.traverse(()=>{}); L.forEach((p,i)=>p.root.traverse((o)=>{ if(o.isMesh){ const a=o.geometry.attributes.position.array; for(const v of a) if(!(v===v)){ console.error('NaN in',i,a.length); break; } } }));
 L.forEach((p, i) => { p.root.position.set((i - 3) * 1.25, 0, 0); s.scene.add(p.root); });
  s.update = (lt) => { L.forEach((p, i) => p.run ? (i < 5 && lt > 0.5 ? p.run(i * 1.3 + lt) : p.pose({})) : p.pose()); if (lt < 1) s.look(0, 1.6, 10.5, 0, 1.3, 0); else { const x = [-3.75, -2.5, -1.25][Math.floor(lt) - 1] ?? 3.1; s.look(x + 0.3, 1.9, 3.4, x, 1.7, 0); } s.ap = 0.2; }; return s; } }];
