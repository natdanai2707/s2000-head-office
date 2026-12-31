// Offline-render export (design/tools/render_interior.py): loaded into a viewer page opened with ?export&theme=raw.
// Bakes the visible scene into one GLB: themed faces split by palette slot (material "slot_<name>"), other faces keep the viewer
// material's name (DAE key, f_<furniture part>, steel_bim ...). Blender then builds its own physical materials by name.
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import { S } from '../../viewer/theme.js';
const SLOT = Object.fromEntries(Object.entries(S).map(([k, v]) => [v, k]));
const visible = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
const hex = (c) => (c ? '#' + c.getHexString() : '#888888');
window.S2K_EXPORT = async (box) => {
  const src = window.S2K_SCENE; src.updateMatrixWorld(true);
  const out = new THREE.Scene(), cache = new Map();
  const mat = (name, m) => { if (!cache.has(name)) { const n = new THREE.MeshStandardMaterial({ color: m && m.color ? m.color : 0x888888,
    roughness: m && m.roughness != null ? m.roughness : 0.7, metalness: m && m.metalness != null ? m.metalness : 0, transparent: !!(m && m.transparent), opacity: m ? m.opacity : 1 });
    n.name = name; cache.set(name, n); } return cache.get(name); };
  const inBox = (p) => !box || (p.x > box[0] && p.x < box[1] && -p.z > box[2] && -p.z < box[3]);
  let tris = 0, dup = 0; const seen = new Set();   // the viewer geometry is double-sided (each face twice, reversed): keep one
  const best = new Map(); let pass = 1, uid = 0;
  const walk = (o) => {
    if (!o.isMesh || !visible(o) || o.isInstancedMesh) return;
    const m = Array.isArray(o.material) ? o.material[0] : o.material; if (!m || m.isShaderMaterial) return;
    const g0 = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry, P = g0.getAttribute('position'); if (!P) return;
    const slot = g0.getAttribute('aSlot'), themed = slot && m.customProgramCacheKey && m.customProgramCacheKey() === 's2k-theme';
    const base = m.name || (m.color ? 'col_' + hex(m.color) : 'unnamed');
    const buckets = new Map(), v = new THREE.Vector3(), c = new THREE.Vector3();
    for (let f = 0; f < P.count / 3; f++) {
      c.set(0, 0, 0); for (let k = 0; k < 3; k++) c.add(v.fromBufferAttribute(P, f * 3 + k).applyMatrix4(o.matrixWorld)); c.multiplyScalar(1 / 3);
      if (!inBox(c)) continue;
      const ks = []; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(P, f * 3 + k).applyMatrix4(o.matrixWorld); ks.push(`${Math.round(v.x * 500)},${Math.round(v.y * 500)},${Math.round(v.z * 500)}`); }
      const key = ks.sort().join('|'), me = ++uid, sv = themed ? slot.getX(f * 3) : 0, pr = sv === 1 || sv === 11 ? 3 : sv > 0 ? 2 : 1;   // floor beats steel beats untreated
      if (pass === 1) { const b = best.get(key); if (!b || pr > b.pr) best.set(key, { pr, id: me }); continue; }
      if (best.get(key).id !== me) { dup++; continue; }
      const sl = themed ? slot.getX(f * 3) : 0, name = sl > 0 ? 'slot_' + SLOT[sl] : base;
      if (pass === 1) continue;
      if (!buckets.has(name)) buckets.set(name, []); const b = buckets.get(name);
      for (let k = 0; k < 3; k++) { v.fromBufferAttribute(P, f * 3 + k).applyMatrix4(o.matrixWorld); b.push(v.x, v.y, v.z); }
    }
    for (const [name, arr] of buckets) {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(arr, 3)); g.computeVertexNormals();
      out.add(new THREE.Mesh(g, mat(name, m))); tris += arr.length / 9;
    }
  };
  src.traverse(walk); pass = 2; uid = 0; src.traverse(walk);
  const glb = await new GLTFExporter().parseAsync(out, { binary: true });
  const u8 = new Uint8Array(glb); let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
  return { tris, dup, mats: [...cache.keys()], chairs: window.S2K_CHAIRS || [], b64: btoa(s) };
};
