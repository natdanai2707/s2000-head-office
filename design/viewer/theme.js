// Interior colour palettes for the 3D viewer and walk mode (Surf, 30 Dec 2026: "ปรับโทนสีภายในออฟฟิศ ... เป็น Option ในการเลือกสี").
// Reference: a raw-concrete studio office (exposed board-formed concrete soffit and beams, cool light grey walls with a white 50 mm
// mosaic wainscot, warm beige resin floor, light grey painted steel and anodised aluminium frames, birch plywood doors and pantry,
// black HPL desks on chrome X-frame trestles, black leather chairs, black linear LED pendants on wires, warm 3000 K light).
// Nothing in the model changes: every face gets a slot (floor, wall, ceiling, ...) from its normal, its material and the room
// outlines of the option (fengshui.json rooms), and a palette paints the slots. "เดิม" puts the original materials back.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export const S = { keep: 0, floor: 1, ceil: 2, wall: 3, frame: 4, steel: 5, door: 6, wet: 7, pantry: 8, soffit: 9, wallp: 10 };
const NS = 11;
// [colour, roughness, metalness]
export const PALETTES = {
  orig: { th: 'เดิม' },
  raw: { th: 'ปูนเปลือย เทา-เบจ', note: 'ตามรูปอ้างอิง',
    floor: ['#c9b99c', 0.38, 0], ceil: ['#8e8c87', 0.95, 0], wall: ['#d5d7d8', 0.88, 0], frame: ['#b3b6b8', 0.35, 0.7], steel: ['#d0d2d2', 0.5, 0.25],
    door: ['#d6b88a', 0.6, 0], wet: ['#ebe7de', 0.3, 0], pantry: ['#d6b88a', 0.6, 0], soffit: ['#d6d8d9', 0.6, 0.2],
    tile: '#ebe6dc', grout: '#bcb7ac', wain: 1.05,
    furn: { top: '#2d2f31', wood: '#d2b384', leg: '#d4d7d9', seat: '#2a2b2e', screen: '#d5d7d8' }, lamp: '#151618', glow: '#ffd8a8' },
  warm: { th: 'ปูน + ไม้อุ่น', note: 'ไม้โอ๊ก หนังน้ำตาล',
    floor: ['#b99d78', 0.42, 0], ceil: ['#9c978e', 0.95, 0], wall: ['#e3ded4', 0.88, 0], frame: ['#8c8b86', 0.4, 0.6], steel: ['#e4e1da', 0.5, 0.2],
    door: ['#c4955f', 0.55, 0], wet: ['#eee8db', 0.3, 0], pantry: ['#c4955f', 0.55, 0], soffit: ['#e4e1da', 0.6, 0.1],
    tile: '#eee7d8', grout: '#c2b8a6', wain: 1.05,
    furn: { top: '#c4955f', wood: '#c4955f', leg: '#2a2b2d', seat: '#6b4630', screen: '#e3ded4' }, lamp: '#2a2b2d', glow: '#ffcf96' },
  dark: { th: 'ปูน + เหล็กดำ', note: 'กรอบและเหล็กดำด้าน',
    floor: ['#8d8880', 0.35, 0], ceil: ['#706f6b', 0.95, 0], wall: ['#b4b6b7', 0.88, 0], frame: ['#2a2c2e', 0.45, 0.5], steel: ['#2a2c2e', 0.55, 0.3],
    door: ['#a8774b', 0.55, 0], wet: ['#d9d7d1', 0.3, 0], pantry: ['#2f3133', 0.5, 0.2], soffit: ['#3a3c3e', 0.6, 0.2],
    tile: '#d9d6cf', grout: '#9d9a94', wain: 1.05,
    furn: { top: '#2a2b2d', wood: '#a8774b', leg: '#2a2b2d', seat: '#2a2b2e', screen: '#b4b6b7' }, lamp: '#151618', glow: '#ffd8a8' },
};
// colours the person can change (key path, label)
const EDIT = [['floor', 'พื้น'], ['wall', 'ผนัง'], ['tile', 'กระเบื้องผนังล่าง'], ['ceil', 'เพดาน/เสา ปูน'], ['steel', 'เหล็ก/บันได'], ['frame', 'วงกบ อลูมิเนียม'],
  ['door', 'ประตูไม้'], ['pantry', 'ผนังแพนทรี'], ['furn.top', 'หน้าโต๊ะ'], ['furn.leg', 'ขาโต๊ะ'], ['furn.seat', 'เก้าอี้']];
const SPEC = 'อ้างอิง: เพดานและเสาปูนเปลือย ผนังสีเทาอ่อนด้าน ผนังล่างโมเสกขาว 5 ซม. สูง 1.05 ม. พื้นอีพ็อกซี่สีเบจ เหล็กและบันไดสีเทาขาว ' +
  'วงกบอลูมิเนียมอบสีเงิน ประตูและแพนทรีไม้เบิร์ชพลาย โต๊ะ HPL ดำ ขาโครเมียมแบบ X เก้าอี้หนังดำ ไฟ LED เส้นแขวนลวด 3000K';

const KEEP = /^(sanitary|stainless_tank|pump|machine|tree|ashoka|Plastic_Leather|CarPaint_Matte_Black|cable|Andrasiitti|pond|garden|Vegetation|yard_concrete|site_ground|LED|Glass|PolyCarbonate|Metal_Pattern|chain_link|_3D_knit|material_0#|material_1#|material_2#|aluzinc)/;
const FRAME = /^(Alumin|Metal1#|Steel_Brushed|_2\.STAINLESS|Metal_Galvanized|Metal_Silver|iDrawnics)/;
const STEELK = /^__Color_M07_4/;
const SKIPTY = new Set(['site', 'parking', 'tree', 'fence', 'factory', 'machine', 'sanitary', 'furniture', 'sign', 'glass', 'window']);
const inBox = (x, y, z) => x > -2.6 && x < 28.3 && y > -1.0 && y < 24.3 && z > -0.1 && z < 8.0;
const LV = (z) => (z >= 3.62 ? 3.69 : 0.59);

/** room lookup: kind of the room that holds (x, y, z), or null (yards are outside) */
export function roomFinder(rooms) {
  const R = (rooms || []).filter(r => r.k !== 'yard');
  return (x, y, z) => {
    const fl = z >= 3.62 ? 2 : 1;
    for (const r of R) {
      const a = r.r;
      if (x >= a[0] && x <= a[1] && y >= a[2] && y <= a[3] && r.fl === fl) return r.k;
    }
    for (const r of R) {                     // 1F hall is double height: above 2F level it is the void
      const a = r.r;
      if (fl === 2 && r.fl === 1 && r.k === 'hall' && x >= a[0] && x <= a[1] && y >= a[2] && y <= a[3]) return 'void';
    }
    return null;
  };
}

/** one slot per face (written on its 3 vertices) from three-space positions of a non-indexed geometry */
export function faceSlots(pos, ty, key, inside) {
  const nv = pos.length / 3, out = new Float32Array(nv);
  if (SKIPTY.has(ty) || KEEP.test(key)) return out;
  const frame = FRAME.test(key), steelK = STEELK.test(key);
  for (let f = 0; f < nv / 3; f++) {
    const o = f * 9;
    // three (X, Y up, Z) -> local (x = X, y = -Z, z = Y)
    const ax = pos[o], ay = -pos[o + 2], az = pos[o + 1], bx = pos[o + 3], by = -pos[o + 5], bz = pos[o + 4], cx = pos[o + 6], cy = -pos[o + 8], cz = pos[o + 7];
    const ux = bx - ax, uy = by - ay, uz = bz - az, vx = cx - ax, vy = cy - ay, vz = cz - az;
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const L = Math.hypot(nx, ny, nz);
    if (L < 1e-9) continue;
    nx /= L; ny /= L; nz /= L;
    const x = (ax + bx + cx) / 3, y = (ay + by + cy) / 3, z = (az + bz + cz) / 3;
    let s = 0;
    const up = nz > 0.7, dn = nz < -0.7;
    const probe = (d) => (up || dn ? inside(x, y, z + nz * 0.05) : inside(x + nx * d, y + ny * d, z));
    if (ty === 'steel' || ty === 'guard' || ty === 'steel_placeholder' || ty === 'stair' || steelK) s = inBox(x, y, z) ? S.steel : 0;
    else if (ty === 'door') s = probe(0.25) ? S.door : 0;
    else if (frame) s = probe(0.25) || probe(-0.25) ? S.frame : 0;
    else if (ty === 'roof') s = dn && inside(x, y, z - 0.1) ? S.soffit : 0;
    else if (up) s = inside(x, y, z + 0.05) && Math.abs(z - LV(z + 0.01)) < 0.2 ? S.floor : 0;
    else if (dn) s = inside(x, y, z - 0.05) && z - LV(z - 0.05) > 1.9 ? S.ceil : 0;
    else { const k = inside(x + nx * 0.25, y + ny * 0.25, z); s = !k ? 0 : ty === 'structure_rc' ? S.ceil : k === 'wc' ? S.wet : k === 'food' ? S.pantry : k === 'void' ? S.wallp : S.wall; }
    out[f * 3] = out[f * 3 + 1] = out[f * 3 + 2] = s;
  }
  return out;
}

const U = {
  uCol: { value: Array.from({ length: NS }, () => new THREE.Color()) }, uRM: { value: Array.from({ length: NS }, () => new THREE.Vector2(0.8, 0)) },
  uTile: { value: new THREE.Color() }, uGrout: { value: new THREE.Color() }, uWain: { value: 1.05 },
};
const VS_HEAD = 'attribute float aSlot;\nvarying float vSlot; varying vec3 vTP; varying vec3 vTN;\n';
const FS_HEAD = `uniform vec3 uCol[${NS}]; uniform vec2 uRM[${NS}]; uniform vec3 uTile; uniform vec3 uGrout; uniform float uWain;
varying float vSlot; varying vec3 vTP; varying vec3 vTN;
float th31(vec3 p){ p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float tvn(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(th31(i), th31(i + vec3(1,0,0)), f.x), mix(th31(i + vec3(0,1,0)), th31(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(th31(i + vec3(0,0,1)), th31(i + vec3(1,0,1)), f.x), mix(th31(i + vec3(0,1,1)), th31(i + vec3(1,1,1)), f.x), f.y), f.z); }
`;
const FS_COLOR = `
  int tS = int(vSlot + 0.5);
  if (tS > 0) {
    vec3 c = uCol[tS];
    vec3 an = abs(vTN);
    vec2 wuv = vec2(an.x > an.z ? vTP.z : vTP.x, vTP.y);
    if (tS == 2) { c *= 0.84 + 0.22 * tvn(vTP * 1.6) + 0.07 * tvn(vTP * 11.0); }                       // raw concrete, cloudy
    else if (tS == 1) { c *= 0.97 + 0.05 * tvn(vTP * 0.7); }                                             // resin floor
    else if (tS == 3 || tS == 7) {
      float lv = vTP.y > 3.62 ? 3.69 : 0.59; float hh = vTP.y - lv;
      if (tS == 7 || (hh > -0.1 && hh < uWain)) {                                                      // 48 mm mosaic + 3 mm grout
        vec2 g = wuv / 0.048; vec2 f = fract(g); vec2 fw = fwidth(g);
        float gr = 1.0 - smoothstep(0.07 - fw.x, 0.07 + fw.x, f.x) * smoothstep(0.07 - fw.y, 0.07 + fw.y, f.y);
        float far = clamp(max(fw.x, fw.y) * 2.5 - 0.5, 0.0, 1.0);               // far away: the average, not moire
        c = mix(mix(uTile * (0.94 + 0.09 * th31(vec3(floor(g), 1.0))), uGrout, gr), mix(uTile, uGrout, 0.16), far);
        if (tS == 3 && hh > uWain - 0.012) c = uGrout;
      }
    }
    else if (tS == 6 || tS == 8) {                                                                       // birch ply: soft grain, 1.22 m panels
      c *= 0.93 + 0.09 * tvn(vec3(wuv.x * 3.0, wuv.y * 0.35, 0.0)) + 0.03 * tvn(vec3(wuv * 40.0, 2.0));
      if (tS == 8 && fract(wuv.x / 1.22) < 0.004) c *= 0.55;
      if (tS == 6) c *= 0.96 + 0.04 * step(0.5, fract(vTP.y));
    }
    diffuseColor.rgb = c;
  }`;
function themedMaterial(orig) {
  const m = orig.clone(); m.clippingPlanes = orig.clippingPlanes;      // clone() copies the planes: keep the shared level cut
  m.color = new THREE.Color(1, 1, 1).copy(orig.color);
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + VS_HEAD)
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvSlot = aSlot; vTP = (modelMatrix * vec4(transformed, 1.0)).xyz; vTN = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + FS_HEAD)
      .replace('#include <color_fragment>', '#include <color_fragment>' + FS_COLOR)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n  if (tS > 0) roughnessFactor = uRM[tS].x;')
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n  if (tS > 0) metalnessFactor = uRM[tS].y;');
  };
  m.customProgramCacheKey = () => 's2k-theme';
  return m;
}

// ---------------------------------------------------------------- furniture in the palette's style
const T = (x, y, z) => new THREE.Vector3(x, z, -y);
const YUP = new THREE.Vector3(0, 1, 0);
function tube(a, b, r) {
  const A = T(...a), B = T(...b), d = B.clone().sub(A), L = d.length();
  const g = new THREE.CylinderGeometry(r, r, L, 6, 1, true);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(YUP, d.normalize())); g.translate(...A.clone().add(B).multiplyScalar(0.5).toArray());
  return g.toNonIndexed();
}
function box(c, s) { const g = new THREE.BoxGeometry(s[0], s[2], s[1]).toNonIndexed(); g.translate(c[0], c[2], -c[1]); return g; }
const plain = (g) => { const h = new THREE.BufferGeometry(); h.setAttribute('position', g.getAttribute('position')); h.setAttribute('normal', g.getAttribute('normal')); return h; };
/** tops kept, slab/post legs swapped for chrome X-frame trestles, seats in leather, a black linear LED pendant over every top */
function themeFurniture(d, matOpts) {
  const by = { top: [], wood: [], leg: [], seat: [], screen: [], lamp: [], glow: [] };
  for (const s of d.sets) for (const p of s.parts) {
    const work = /^(desk|bench|long|meeting)/.test(s.name), shelf = /shel/.test(s.name);
    const isTop = work && (p.m === 'desk' || p.m === 'walnut' || p.m === 'oak') && p.s[2] <= 0.05;
    if (work && p.m === 'frame' && p.s[2] >= 0.6) continue;                           // old slab/post desk legs
    const k = p.m === 'frame' ? 'leg' : p.m === 'fabric' || p.m === 'sofa' ? 'seat' : p.m === 'screen' ? 'screen'
      : shelf ? 'wood' : p.m === 'oak' ? 'wood' : 'top';
    by[k].push(box(p.c, p.s));
    if (!isTop) continue;
    const [cx, cy, cz] = p.c, along = p.s[1] >= p.s[0], Ln = Math.max(p.s[0], p.s[1]), W = Math.min(p.s[0], p.s[1]);
    const P = (u, v, z) => (along ? [cx + v, cy + u, z] : [cx + u, cy + v, z]);
    const z0 = cz - p.s[2] / 2 - 0.005, zf = z0 - 0.72, r = 0.011;
    const ue = Ln / 2 - 0.12;
    for (const u of [-ue, ue]) {                                                     // trapezoid end frames
      const vb = W / 2 - 0.05, vt = W / 2 - 0.14;
      by.leg.push(tube(P(u, -vb, zf), P(u, -vt, z0), r), tube(P(u, vb, zf), P(u, vt, z0), r), tube(P(u, -vt, z0 - 0.01), P(u, vt, z0 - 0.01), r),
        tube(P(u, -vb + 0.04, zf + 0.16), P(u, vb - 0.04, zf + 0.16), r * 0.8));
    }
    by.leg.push(tube(P(-ue, 0, zf + 0.16), P(ue, 0, z0 - 0.02), r * 0.8), tube(P(-ue, 0, z0 - 0.02), P(ue, 0, zf + 0.16), r * 0.8));   // X brace
    if (Ln >= 0.7) {                                                                  // pendant: 50 x 60 bar, 2.17 m over the floor, warm strip under it
      const zl = zf + 2.17, l = Math.min(Ln - 0.04, 2.4);
      by.lamp.push(box(P(0, 0, zl + 0.03), along ? [0.05, l, 0.06] : [l, 0.05, 0.06]));
      by.glow.push(box(P(0, 0, zl - 0.002), along ? [0.03, l - 0.02, 0.004] : [l - 0.02, 0.03, 0.004]));
      for (const u of [-l / 2 + 0.15, l / 2 - 0.15]) by.lamp.push(box(P(u, 0, zl + 0.06 + 0.45), [0.004, 0.004, 0.9]));
    }
  }
  const grp = new THREE.Group(), mats = {};
  for (const [k, list] of Object.entries(by)) {
    if (!list.length) continue;
    const g = mergeGeometries(list.map(plain));
    const m = k === 'glow' ? new THREE.MeshBasicMaterial(Object.assign({ color: 0xffd8a8 }, matOpts)) : new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.6, metalness: 0 }, matOpts));
    mats[k] = m; const me = new THREE.Mesh(g, m); me.castShadow = k !== 'glow'; me.receiveShadow = true; me.userData.furn = { m: k, n: d.sets.length }; grp.add(me);
  }
  return { grp, mats };
}

// ---------------------------------------------------------------- the theme object
const LS = 's2k_theme_v1';
export function createTheme({ rooms }) {
  const inside = roomFinder(rooms);
  const meshes = [];                     // { mesh, orig, themed }
  const tmats = new Map();
  const steelMats = [];                  // BIM steel overlay materials: { mat, orig }
  let FUR = null;                        // { origMeshes, grp, mats }
  let saved = {}; try { saved = JSON.parse(localStorage.getItem(LS) || '{}'); } catch (e) { saved = {}; }
  const custom = saved.custom || {};
  const qs = new URLSearchParams(location.search);
  let cur = PALETTES[qs.get('theme')] ? qs.get('theme') : PALETTES[saved.id] ? saved.id : 'orig';
  const listeners = [];
  const get = (id, path) => { const c = (custom[id] || {})[path]; if (c) return c; const p = PALETTES[id]; const v = path.includes('.') ? p.furn[path.split('.')[1]] : p[path]; return Array.isArray(v) ? v[0] : v; };
  const save = () => { try { localStorage.setItem(LS, JSON.stringify({ id: cur, custom })); } catch (e) { /* private mode */ } };

  function register(mesh, ty, key) {
    const orig = mesh.material;
    if (orig && orig.customProgramCacheKey && orig.customProgramCacheKey() === 'expanded-mesh') {        // stair and void guards: painted like the steel
      if (!steelMats.some(s => s.mat === orig)) addSteel(orig); return;
    }
    if (!orig || orig.transparent || orig.onBeforeCompile !== THREE.Material.prototype.onBeforeCompile || (orig.emissive && orig.emissive.getHex() !== 0)) return;
    const slots = faceSlots(mesh.geometry.getAttribute('position').array, ty, key, inside);
    if (!slots.some(v => v > 0)) return;
    mesh.geometry.setAttribute('aSlot', new THREE.BufferAttribute(slots, 1));
    if (!tmats.has(orig)) tmats.set(orig, themedMaterial(orig));
    meshes.push({ mesh, orig, themed: tmats.get(orig) });
    if (cur !== 'orig') mesh.material = tmats.get(orig);
  }
  function addSteel(mat) { steelMats.push({ mat, orig: mat.color.clone() }); paintSteel(); }
  function paintSteel() { for (const s of steelMats) s.mat.color.copy(cur === 'orig' ? s.orig : new THREE.Color(get(cur, 'steel'))); }
  function attachFurniture(origGroup, data, matOpts = {}) {
    if (!data || !origGroup) return;
    const { grp, mats } = themeFurniture(data, matOpts);
    FUR = { origMeshes: [...origGroup.children], grp, mats }; origGroup.add(grp); paintFurniture();
  }
  function paintFurniture() {
    if (!FUR) return;
    const on = cur !== 'orig'; FUR.grp.visible = on; FUR.origMeshes.forEach(m => m.visible = !on);
    if (!on) return;
    const p = PALETTES[cur], M = FUR.mats;
    const set = (k, hex, r, mt) => { if (M[k]) { M[k].color.set(hex); if (r != null) M[k].roughness = r; if (mt != null) M[k].metalness = mt; } };
    set('top', get(cur, 'furn.top'), 0.5, 0); set('wood', get(cur, 'furn.wood'), 0.55, 0); set('screen', get(cur, 'furn.screen'), 0.8, 0);
    const leg = new THREE.Color(get(cur, 'furn.leg')), chrome = leg.getHSL({}).l > 0.5;
    set('leg', get(cur, 'furn.leg'), chrome ? 0.28 : 0.5, chrome ? 0.55 : 0.3); set('seat', get(cur, 'furn.seat'), 0.42, 0);
    set('lamp', p.lamp, 0.5, 0.2); if (M.glow) M.glow.color.set(p.glow);
  }
  function apply(id) {
    if (!PALETTES[id]) return; cur = id; save();
    if (id !== 'orig') {
      const p = PALETTES[id];
      for (const [k, i] of Object.entries(S)) {
        if (!i) continue; const kk = k === 'wallp' ? 'wall' : k, v = p[kk];
        U.uCol.value[i].set(get(id, kk)); U.uRM.value[i].set(v[1], v[2]);
      }
      U.uTile.value.set(get(id, 'tile')); U.uGrout.value.set(p.grout); U.uWain.value = p.wain;
    }
    for (const m of meshes) m.mesh.material = id === 'orig' ? m.orig : m.themed;
    paintSteel(); paintFurniture(); listeners.forEach(f => f(id));
  }
  // ---- UI: a button that opens a small palette box
  function mountUI(host, btnClass = '') {
    if (!document.getElementById('s2k-theme-css')) {
      const st = document.createElement('style'); st.id = 's2k-theme-css';
      st.textContent = `#s2kTheme{position:fixed;right:10px;top:84px;z-index:5;width:250px;max-height:70vh;overflow:auto;background:rgba(14,24,44,.94);color:#f2f0ea;padding:10px;font-size:12px;line-height:1.4;display:none}
#s2kTheme.open{display:block}#s2kTheme h4{margin:0 0 6px;font-size:13px}#s2kTheme .pal{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:8px}
#s2kTheme .pal button.on{background:#f2f0ea;color:#0e182c}#s2kTheme label{display:flex;align-items:center;justify-content:space-between;gap:6px;margin:3px 0}
#s2kTheme input[type=color]{width:42px;height:22px;border:0;padding:0;background:none}#s2kTheme p{margin:8px 0 0;opacity:.8}
#s2kTheme .sw{display:flex;gap:2px;margin:-2px 0 8px}#s2kTheme .sw i{flex:1;height:10px}
@media(max-width:700px){#s2kTheme{left:10px;right:10px;width:auto;top:auto;bottom:150px;max-height:45vh}}`;
      document.head.appendChild(st);
    }
    const btn = document.createElement('button'); if (btnClass) btn.className = btnClass; host.appendChild(btn);
    const box = document.createElement('div'); box.id = 's2kTheme'; document.body.appendChild(box);
    const label = () => { btn.textContent = `โทนสี: ${PALETTES[cur].th}`; btn.classList.toggle('on', cur !== 'orig'); };
    const draw = () => {
      box.innerHTML = '';
      const h = document.createElement('h4'); h.textContent = 'โทนสีภายในออฟฟิศ'; box.appendChild(h);
      const pal = document.createElement('div'); pal.className = 'pal'; box.appendChild(pal);
      for (const [id, p] of Object.entries(PALETTES)) {
        const b = document.createElement('button'); b.textContent = p.th; b.className = id === cur ? 'on' : '';
        b.onclick = (e) => { e.stopPropagation(); apply(id); draw(); label(); }; pal.appendChild(b);
      }
      if (cur === 'orig') { const p = document.createElement('p'); p.textContent = 'สีเดิมของโมเดล เลือกโทนด้านบนเพื่อดูแบบตกแต่ง'; box.appendChild(p); return; }
      const sw = document.createElement('div'); sw.className = 'sw';
      for (const k of ['ceil', 'wall', 'tile', 'floor', 'steel', 'door', 'furn.top', 'furn.seat']) { const i = document.createElement('i'); i.style.background = get(cur, k); sw.appendChild(i); }
      box.appendChild(sw);
      for (const [k, th] of EDIT) {
        const l = document.createElement('label'); const s = document.createElement('span'); s.textContent = th;
        const inp = document.createElement('input'); inp.type = 'color'; inp.value = get(cur, k);
        inp.oninput = () => { (custom[cur] = custom[cur] || {})[k] = inp.value; apply(cur); };
        inp.onchange = () => draw();
        l.append(s, inp); box.appendChild(l);
      }
      const rs = document.createElement('button'); rs.textContent = 'คืนค่าสีของโทนนี้'; rs.style.marginTop = '6px';
      rs.onclick = (e) => { e.stopPropagation(); delete custom[cur]; apply(cur); draw(); }; box.appendChild(rs);
      const p = document.createElement('p'); p.textContent = SPEC; box.appendChild(p);
    };
    btn.onclick = (e) => { e.stopPropagation(); const o = !box.classList.contains('open'); box.classList.toggle('open', o); if (o) draw(); };
    box.addEventListener('pointerdown', e => e.stopPropagation()); box.addEventListener('click', e => e.stopPropagation());
    label(); listeners.push(label);
    return { btn, box };
  }
  /** warm 3000 K feel while a palette is on: the lights given are tinted, and put back for "เดิม" */
  function warmLights(list) {
    const L = list.map(l => ({ l, c: l.color.clone(), g: l.groundColor ? l.groundColor.clone() : null }));
    const warm = new THREE.Color('#fff8ef'), wg = new THREE.Color('#aaa294');
    const f = (id) => L.forEach(o => { o.l.color.copy(id === 'orig' ? o.c : o.c.clone().multiply(warm)); if (o.g) o.l.groundColor.copy(id === 'orig' ? o.g : wg); });
    listeners.push(f); f(cur);
  }
  return { register, addSteel, attachFurniture, apply, mountUI, warmLights, get current() { return cur; } };
}
/** rooms key of a model folder: model_c -> C ... model_f has D's layout; the original model -> O */
export const roomsKey = (opt) => ({ C: 'C', D: 'D', E: 'E', F: 'D' }[(opt || '').toUpperCase()] || 'O');
