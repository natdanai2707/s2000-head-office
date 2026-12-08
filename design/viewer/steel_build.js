// Shared by the 3D viewer (app.src.js) and walk mode (walk.src.js): Phase 3 BIM steel meshes (model/steel.json), PV panels (model/pv.json)
// and the cut of the architect's old frames (model/old_frames.json from structure/tools/old_frames.py).
import * as THREE from 'three';
export const STEEL_RGB = [108 / 255, 140 / 255, 174 / 255];
const T = (x, y, z) => new THREE.Vector3(x, z, -y);           // local (x along road, y to factory, z up) -> three
export function profileShape(p) {
  const k = 0.001, H = p.H * k, B = p.B * k, tw = p.tw * k, tf = p.tf * k, sh = new THREE.Shape();
  const poly = (pts) => { sh.moveTo(pts[0][0], pts[0][1]); pts.slice(1).forEach(q => sh.lineTo(q[0], q[1])); sh.closePath(); };
  if (p.shape === 'H') poly([[-B / 2, -H / 2], [B / 2, -H / 2], [B / 2, -H / 2 + tf], [tw / 2, -H / 2 + tf], [tw / 2, H / 2 - tf], [B / 2, H / 2 - tf], [B / 2, H / 2], [-B / 2, H / 2], [-B / 2, H / 2 - tf], [-tw / 2, H / 2 - tf], [-tw / 2, -H / 2 + tf], [-B / 2, -H / 2 + tf]]);
  else if (p.shape === 'RHS') { poly([[-B / 2, -H / 2], [B / 2, -H / 2], [B / 2, H / 2], [-B / 2, H / 2]]); const h = new THREE.Path(); h.moveTo(-B / 2 + tw, -H / 2 + tw); h.lineTo(-B / 2 + tw, H / 2 - tw); h.lineTo(B / 2 - tw, H / 2 - tw); h.lineTo(B / 2 - tw, -H / 2 + tw); h.closePath(); sh.holes.push(h); }
  else if (p.shape === 'PIPE') { sh.absarc(0, 0, H / 2, 0, Math.PI * 2, false); const h = new THREE.Path(); h.absarc(0, 0, H / 2 - tw, 0, Math.PI * 2, true); sh.holes.push(h); }
  else if (p.shape === 'C') { const C = p.C * k; poly([[0, -H / 2], [B, -H / 2], [B, -H / 2 + C], [B - tw, -H / 2 + C], [B - tw, -H / 2 + tw], [tw, -H / 2 + tw], [tw, H / 2 - tw], [B - tw, H / 2 - tw], [B - tw, H / 2 - C], [B, H / 2 - C], [B, H / 2], [0, H / 2]]); }
  else if (p.shape === 'L') poly([[0, 0], [B, 0], [B, tw], [tw, tw], [tw, H], [0, H]]);
  else poly([[-B / 2, -H / 2], [B / 2, -H / 2], [B / 2, H / 2], [-B / 2, H / 2]]);
  return sh;
}
/** Members (extruded profiles or precomputed clipped meshes) + connection plates. Returns [{mesh, kind: 'member'|'plate', data}]. */
export function buildSteel(d, base, pmat) {
  const out = [], shapes = {};
  for (const [k, p] of Object.entries(d.profiles)) shapes[k] = profileShape(p);
  for (const m of d.members) {
    if (m.mesh) {
      const pos = new Float32Array(m.mesh.length);
      for (let i = 0; i < m.mesh.length; i += 3) { pos[i] = m.mesh[i]; pos[i + 1] = m.mesh[i + 2]; pos[i + 2] = -m.mesh[i + 1]; }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.computeVertexNormals();
      const me = new THREE.Mesh(g, base); me.userData.steel = m; out.push({ mesh: me, kind: 'member', data: m }); continue;
    }
    for (const pc of m.pc) {
      const a = new THREE.Vector3(...pc.a), b = new THREE.Vector3(...pc.b), L = a.distanceTo(b); if (L < 1e-3) continue;
      const dz = b.clone().sub(a).normalize(), w = new THREE.Vector3(...pc.w), xr = w.clone().cross(dz).normalize();
      const g = new THREE.ExtrudeGeometry(shapes[m.prof], { depth: L, bevelEnabled: false, curveSegments: 10 });
      const me = new THREE.Mesh(g, base);
      const mtx = new THREE.Matrix4().makeBasis(T(xr.x, xr.y, xr.z), T(w.x, w.y, w.z), T(dz.x, dz.y, dz.z)); mtx.setPosition(T(a.x, a.y, a.z));
      me.applyMatrix4(mtx); me.userData.steel = Object.assign({ part: pc.part, asm: pc.asm, cut: pc.cut }, m); out.push({ mesh: me, kind: 'member', data: m });
    }
  }
  for (const p of d.plates) {
    const g = new THREE.BoxGeometry(p.s[0] / 1000, p.s[1] / 1000, p.s[2] / 1000); const me = new THREE.Mesh(g, pmat);
    const u = new THREE.Vector3(...p.u), v = new THREE.Vector3(...p.v), n = u.clone().cross(v);
    const mtx = new THREE.Matrix4().makeBasis(T(u.x, u.y, u.z), T(v.x, v.y, v.z), T(n.x, n.y, n.z)); mtx.setPosition(T(...p.c));
    me.applyMatrix4(mtx); me.userData.plate = Object.assign({ title: (d.conn[p.t] || {}).title, util: (d.conn[p.t] || {}).util }, p); out.push({ mesh: me, kind: 'plate', data: p });
  }
  if (d.rc && d.rc.length) {                                   // option C: RC foundations / piers / piles (structure/c/model/rc.json)
    const cm = new THREE.MeshStandardMaterial({ color: 0xb8b4ae, roughness: 0.9, transparent: true, opacity: 0.85 });
    for (const p of d.rc) {
      const g = p.cyl ? new THREE.CylinderGeometry(p.s[0] / 2000, p.s[0] / 2000, p.s[2] / 1000, 12).rotateX(Math.PI / 2) : new THREE.BoxGeometry(p.s[0] / 1000, p.s[1] / 1000, p.s[2] / 1000);
      const me = new THREE.Mesh(g, cm), u = new THREE.Vector3(...p.u), v = new THREE.Vector3(...p.v), n = u.clone().cross(v);
      const mtx = new THREE.Matrix4().makeBasis(T(u.x, u.y, u.z), T(v.x, v.y, v.z), T(n.x, n.y, n.z)); mtx.setPosition(T(...p.c));
      me.applyMatrix4(mtx); me.userData.plate = { title: p.title, util: p.util, t: p.t, k: p.k }; out.push({ mesh: me, kind: 'plate', data: p });
    }
  }
  return out;
}
/** PV panels as boxes; returns a Group. */
export function buildPV(d, mat) {
  const grp = new THREE.Group();
  for (const p of d.panels) {
    const me = new THREE.Mesh(new THREE.BoxGeometry(p.x1 - p.x0, d.panel.t, p.y1 - p.y0), mat);
    me.position.copy(T(...p.c)); me.rotation.z = p.tilt * Math.PI / 180; me.castShadow = true;
    me.userData.pv = Object.assign({ n: d.n, kWp: d.kWp, area: d.area_m2 }, p); grp.add(me);
  }
  return grp;
}
/** Old-frame cutter: returns f(posArray, faceObjOfChunk, nTris) -> copy of posArray with the old members' triangles collapsed, or null. */
export function oldFrameCutter(oldf) {
  const HIDE = new Set(oldf.hide || []), NARROW = new Set(oldf.narrow_only || []);
  // roof sheet + old purlins in one object: wide triangles are sheet (shortest altitude > 0.6 m), narrow strips are purlins
  const wideTri = (pa, t) => { const k = t * 9, P = (i) => new THREE.Vector3(pa[k + i * 3], pa[k + i * 3 + 1], pa[k + i * 3 + 2]);
    const a = P(0), b = P(1), c = P(2), ar = b.clone().sub(a).cross(c.clone().sub(a)).length();
    const L = Math.max(a.distanceTo(b), b.distanceTo(c), c.distanceTo(a)); return ar / L > 0.6; };
  return (pa, fo, nt, keep = () => false) => {
    if (!fo) return null; let cut = null;
    for (let t = 0; t < nt; t++) {
      const oid = fo[t];
      if (oid != null && !keep(oid) && (HIDE.has(oid) || (NARROW.has(oid) && !wideTri(pa, t)))) { if (!cut) cut = pa.slice(); for (let k = t * 9; k < t * 9 + 9; k++) cut[k] = 0; }
    }
    return cut;
  };
}
/** Expanded metal mesh (SketchUp "Metal_Pattern_F" texture, lost in the lite DAE): diamond openings cut in the fragment shader
 *  from world coordinates (no UVs in geo.bin), so the panel reads as a see-through mesh. Diamond 60 x 30 mm, strand ~ 22 %. */
export function expandedMesh(mat) {
  mat.color = new THREE.Color(0x4a4e55); mat.metalness = 0.25; mat.roughness = 0.5; mat.side = THREE.DoubleSide; mat.transparent = false;
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec3 vWN;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz; vWN = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec3 vWN;')
      .replace('void main() {', `void main() {
  vec3 an = abs(vWN); vec2 uv = an.x > an.z ? (an.x > an.y ? vWP.zy : vWP.xz) : (an.z > an.y ? vWP.xy : vWP.xz);
  vec2 q = vec2(uv.x / 0.060, uv.y / 0.030); q.x += 0.5 * floor(q.y);
  float d = abs(fract(q.x) - 0.5) + abs(fract(q.y) - 0.5);
  if (d < 0.39) discard;`);
  };
  mat.customProgramCacheKey = () => 'expanded-mesh'; return mat;
}
/** Chain-link fence mesh (water tank yard): galvanised wire, 50 mm diamonds cut in the fragment shader from world coordinates. */
export function chainLink(mat) {
  mat.color = new THREE.Color(0x9ca2a8); mat.metalness = 0.5; mat.roughness = 0.45; mat.side = THREE.DoubleSide; mat.transparent = false;
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec3 vWN;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz; vWN = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec3 vWN;')
      .replace('void main() {', `void main() {
  vec3 an = abs(vWN); vec2 uv = an.x > an.z ? (an.x > an.y ? vWP.zy : vWP.xz) : (an.z > an.y ? vWP.xy : vWP.xz);
  vec2 q = vec2(uv.x + uv.y, uv.x - uv.y) / 0.0707;
  vec2 f = abs(fract(q) - 0.5);
  if (min(f.x, f.y) > 0.07) discard;`);
  };
  mat.customProgramCacheKey = () => 'chain-link'; return mat;
}
/** Furniture (design/tools/furniture.py -> model/furniture.json): boxes merged into one mesh per material. Returns a Group;
 *  each mesh carries userData.furn = {sets} for picking, and the merged non-indexed geometry doubles as walk collision. */
export function buildFurniture(d, matOpts = {}) {
  const grp = new THREE.Group(), by = {};
  for (const s of d.sets) for (const p of s.parts) (by[p.m] = by[p.m] || []).push(p);
  for (const [m, parts] of Object.entries(by)) {
    const pos = [], nor = [];
    for (const p of parts) {
      const b = new THREE.BoxGeometry(p.s[0], p.s[2], p.s[1]).toNonIndexed(); b.translate(p.c[0], p.c[2], -p.c[1]);
      pos.push(...b.getAttribute('position').array); nor.push(...b.getAttribute('normal').array);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    const c = d.colors[m] || [0.6, 0.6, 0.6];
    const mat = new THREE.MeshStandardMaterial(Object.assign({ color: new THREE.Color(c[0], c[1], c[2]), roughness: m === 'walnut' || m === 'oak' ? 0.55 : 0.8, metalness: m === 'frame' ? 0.4 : 0.0 }, matOpts));
    const me = new THREE.Mesh(g, mat); me.castShadow = true; me.receiveShadow = true; me.userData.furn = { m, n: d.sets.length }; grp.add(me);
  }
  return grp;
}
/** Perforated steel treads + guard infill (SketchUp "Metal_Pattern_B": its texture averages to near black because most of it is holes;
 *  drawn flat that made the stair pitch black). Galvanised grey sheet with a 40 mm grid of dark round holes, shaded not cut (treads stay solid). */
export function perforatedSteel(mat) {
  mat.color = new THREE.Color(0x9aa1a9); mat.metalness = 0.25; mat.roughness = 0.55; mat.transparent = false; mat.opacity = 1;
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec3 vWN;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz; vWN = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec3 vWN;')
      .replace('#include <color_fragment>', `#include <color_fragment>
  vec3 an = abs(vWN); vec2 uv = an.x > an.z ? (an.x > an.y ? vWP.zy : vWP.xz) : (an.z > an.y ? vWP.xy : vWP.xz);
  vec2 f = fract(uv / 0.040) - 0.5; float hole = 1.0 - smoothstep(0.24, 0.30, length(f));
  diffuseColor.rgb *= mix(1.0, 0.35, hole);`);
  };
  mat.customProgramCacheKey = () => 'perforated-steel'; return mat;
}
