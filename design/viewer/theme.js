// Interior colour palettes for the 3D viewer and walk mode (Surf, 30 Dec 2026: "ปรับโทนสีภายในออฟฟิศ ... เป็น Option ในการเลือกสี").
// Reference: a raw-concrete studio office (exposed board-formed concrete soffit and beams, cool light grey walls with a white 50 mm
// mosaic wainscot, warm beige resin floor, light grey painted steel and anodised aluminium frames, birch plywood doors and pantry,
// black HPL desks on chrome X-frame trestles, black leather chairs, black linear LED pendants on wires, warm 3000 K light).
// Nothing in the model changes: every face gets a slot (floor, wall, ceiling, ...) from its normal, its material and the room
// outlines of the option (fengshui.json rooms), and a palette paints the slots. "เดิม" puts the original materials back.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export const S = { keep: 0, floor: 1, ceil: 2, wall: 3, frame: 4, steel: 5, door: 6, wet: 7, pantry: 8, soffit: 9, wallp: 10, floort: 11 };
const NS = 12;
// [colour, roughness, metalness]
export const PALETTES = {
  orig: { th: 'เดิม' },
  raw: { th: 'ปูนเปลือย เทา-เบจ', note: 'ตามรูปอ้างอิง',
    floor: ['#9d9a94', 0.62, 0], floort: ['#d9d4ca', 0.35, 0], ceil: ['#8e8c87', 0.95, 0], wall: ['#eeede9', 0.9, 0], frame: ['#b3b6b8', 0.35, 0.7], steel: ['#d0d2d2', 0.5, 0.25],
    door: ['#d6b88a', 0.6, 0], wet: ['#ebe7de', 0.3, 0], pantry: ['#d6b88a', 0.6, 0], soffit: ['#d6d8d9', 0.6, 0.2],
    tile: '#ebe6dc', grout: '#bcb7ac', wain: 0,
    furn: { top: '#2d2f31', wood: '#d2b384', leg: '#d4d7d9', seat: '#2a2b2e', screen: '#d5d7d8' }, lamp: '#151618', glow: '#ffd8a8' },
  warm: { th: 'ปูน + ไม้อุ่น', note: 'ไม้โอ๊ก หนังน้ำตาล',
    floor: ['#a39d93', 0.62, 0], floort: ['#cbb99d', 0.38, 0], ceil: ['#9c978e', 0.95, 0], wall: ['#e3ded4', 0.88, 0], frame: ['#8c8b86', 0.4, 0.6], steel: ['#e4e1da', 0.5, 0.2],
    door: ['#c4955f', 0.55, 0], wet: ['#eee8db', 0.3, 0], pantry: ['#c4955f', 0.55, 0], soffit: ['#e4e1da', 0.6, 0.1],
    tile: '#eee7d8', grout: '#c2b8a6', wain: 0,
    furn: { top: '#c4955f', wood: '#c4955f', leg: '#2a2b2d', seat: '#6b4630', screen: '#e3ded4' }, lamp: '#2a2b2d', glow: '#ffcf96' },
  dark: { th: 'ปูน + เหล็กดำ', note: 'กรอบและเหล็กดำด้าน',
    floor: ['#85827d', 0.6, 0], floort: ['#9a978f', 0.35, 0], ceil: ['#706f6b', 0.95, 0], wall: ['#b4b6b7', 0.88, 0], frame: ['#2a2c2e', 0.45, 0.5], steel: ['#2a2c2e', 0.55, 0.3],
    door: ['#a8774b', 0.55, 0], wet: ['#d9d7d1', 0.3, 0], pantry: ['#2f3133', 0.5, 0.2], soffit: ['#3a3c3e', 0.6, 0.2],
    tile: '#d9d6cf', grout: '#9d9a94', wain: 0,
    furn: { top: '#2a2b2d', wood: '#a8774b', leg: '#2a2b2d', seat: '#2a2b2e', screen: '#b4b6b7' }, lamp: '#151618', glow: '#ffd8a8' },
};
// colours the person can change (key path, label)
const EDIT = [['floor', 'พื้นคอนกรีตดิบ'], ['floort', 'พื้นกระเบื้องออฟฟิศ'], ['wall', 'ผนัง'], ['tile', 'กระเบื้องห้องน้ำ'], ['ceil', 'เพดาน/เสา ปูน'], ['steel', 'เหล็ก/บันได'], ['frame', 'วงกบ อลูมิเนียม'],
  ['door', 'ประตูไม้'], ['pantry', 'ผนังแพนทรี'], ['furn.top', 'หน้าโต๊ะ'], ['furn.leg', 'ขาโต๊ะ'], ['furn.seat', 'เก้าอี้']];
const SPEC = 'อ้างอิง: เพดานและเสาปูนเปลือย ผนังคอนกรีตทาสีขาวด้าน ห้องน้ำบุกระเบื้องโมเสกเต็มผนัง พื้นโถงและทางเดินคอนกรีตดิบขัดมัน พื้นห้องทำงานกระเบื้อง 60x60 สีเทาครีม เหล็กและบันไดสีเทาขาว ' +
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
    const flr = up && Math.abs(z - LV(z + 0.01)) < 0.2 ? inside(x, y, z + 0.05) : null;
    const TILED = { office: 1, mgr: 1, exec: 1, meet: 1, food: 1, wc: 1 };
    if (flr && ty !== 'steel' && ty !== 'guard' && ty !== 'stair' && ty !== 'door' && !frame) s = TILED[flr] ? S.floort : S.floor;
    else if (ty === 'steel' && !up && !dn && L / 2 > 1.0 && inside(x + nx * 0.25, y + ny * 0.25, z)) s = S.wall;   // big cladding panels facing a room are wall, not steel
    else if (ty === 'steel' || ty === 'guard' || ty === 'steel_placeholder' || ty === 'stair' || steelK) s = inBox(x, y, z) ? S.steel : 0;
    else if (ty === 'door') s = probe(0.25) ? S.door : 0;
    else if (frame) s = probe(0.25) || probe(-0.25) ? S.frame : 0;
    else if (ty === 'roof') s = dn && inside(x, y, z - 0.1) ? S.soffit : 0;
    else if (up) s = 0;
    else if (dn) s = inside(x, y, z - 0.05) && z - LV(z - 0.05) > 1.9 ? S.ceil : 0;
    else { const k = inside(x + nx * 0.25, y + ny * 0.25, z); s = !k ? 0 : ty === 'structure_rc' ? S.ceil : k === 'wc' ? S.wet : k === 'void' ? S.wallp : S.wall; }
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
    else if (tS == 1) { c *= 0.86 + 0.2 * tvn(vTP * 1.3) + 0.06 * tvn(vTP * 9.0); }                     // raw concrete floor, trowelled
    else if (tS == 11) {                                                                                 // 600 x 600 porcelain, 3 mm joints
      vec2 g = vTP.xz / 0.6; vec2 f = fract(g); vec2 fw = fwidth(g);
      float gr = 1.0 - smoothstep(0.005 - fw.x, 0.005 + fw.x, f.x) * smoothstep(0.005 - fw.y, 0.005 + fw.y, f.y);
      c *= 0.97 + 0.05 * th31(vec3(floor(g), 3.0)); c = mix(c, c * 0.72, gr);
    }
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
/** oriented box: centre c (local), half-axes along unit f (depth), side and up are derived; dims [depth, width, height]; tilt about the side axis */
function obox(c, f, dims, tilt = 0) {
  const g = new THREE.BoxGeometry(dims[1], dims[2], dims[0]).toNonIndexed();          // x = side, y = up, z = depth (three local)
  const F = T(f[0], f[1], 0), U = new THREE.Vector3(0, 1, 0), Sd = new THREE.Vector3().crossVectors(U, F).normalize();
  const m = new THREE.Matrix4().makeBasis(Sd, U, F.clone().normalize());
  if (tilt) m.multiply(new THREE.Matrix4().makeRotationX(tilt));
  m.setPosition(T(...c)); g.applyMatrix4(m); return g;
}
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + (b[2] || 0) * k];
/** chairs from the reference: k = 'office' | 'high' | 'ply' | 'ghost' | 'meet'; c = seat centre on the floor (x, y, zf), f = facing (unit, horizontal) */
function chair(by, kind, c, f) {
  const rec = typeof window !== 'undefined' && window.S2K_CHAIRS;               // offline renders swap in the Blender chair assets
  if (rec && kind !== 'ghost') { rec.push({ kind, c: c.map(v => +v.toFixed(4)), f: f.map(v => +v.toFixed(4)) }); return; }
  const sd = [-f[1], f[0], 0], zf = c[2], o = [c[0], c[1], zf];
  const at = (u, v, z) => [o[0] + f[0] * u + sd[0] * v, o[1] + f[1] * u + sd[1] * v, zf + z];
  if (kind === 'office' || kind === 'high' || kind === 'meet') {
    const r = 0.012;
    if (kind === 'meet') {                                                          // cantilever-free 4-star swivel, low back, chrome
      for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + Math.PI / 4; by.leg.push(tube(at(0, 0, 0.06), at(0.3 * Math.cos(a), 0.3 * Math.sin(a), 0.03), r * 1.3)); }
    } else {
      for (let i = 0; i < 5; i++) { const a = i * 2 * Math.PI / 5; const e = at(0.32 * Math.cos(a), 0.32 * Math.sin(a), 0.06);
        by.leg.push(tube(at(0, 0, 0.09), e, r * 1.4)); by.dark.push(box([e[0], e[1], zf + 0.03], [0.05, 0.05, 0.05])); }
    }
    by.leg.push(tube(at(0, 0, 0.08), at(0, 0, 0.40), 0.024));
    by.dark.push(obox(at(0, 0, 0.415), f, [0.36, 0.36, 0.03]));                     // mechanism
    by.seat.push(obox(at(0.01, 0, 0.46), f, [0.48, 0.5, 0.08]));                    // cushion
    const bh = kind === 'high' ? 0.72 : kind === 'meet' ? 0.42 : 0.55, tl = 0.16;
    by.seat.push(obox(at(-0.25 - Math.sin(tl) * bh / 2, 0, 0.53 + bh / 2), f, [0.07, 0.46, bh], -tl));
    if (kind === 'high') by.seat.push(obox(at(-0.27 - Math.sin(tl) * 0.62, 0, 0.53 + 0.68), f, [0.08, 0.3, 0.14], -tl));   // headrest
    by.leg.push(tube(at(-0.12, 0, 0.42), at(-0.27, 0, 0.52), 0.016), tube(at(-0.27, 0, 0.52), at(-0.3, 0, 0.75), 0.016));
    for (const v of [-0.27, 0.27]) {                                                // chrome arm loops + leather pads
      by.leg.push(tube(at(-0.14, v, 0.46), at(-0.12, v, 0.68), r), tube(at(0.14, v, 0.46), at(0.12, v, 0.68), r));
      by.seat.push(obox(at(0, v, 0.69), f, [0.32, 0.06, 0.025]));
    }
  } else if (kind === 'ply') {                                                      // moulded plywood seat + back on chrome rods
    const r = 0.011;
    by.wood.push(obox(at(0.02, 0, 0.45), f, [0.42, 0.46, 0.014], 0.05));
    by.wood.push(obox(at(-0.22, 0, 0.74), f, [0.014, 0.44, 0.22], -0.18));
    by.leg.push(tube(at(-0.12, 0, 0.43), at(-0.21, 0, 0.66), r * 1.2));              // spine
    for (const [u, v] of [[0.17, 0.19], [0.17, -0.19], [-0.16, 0.19], [-0.16, -0.19]]) by.leg.push(tube(at(u * 0.55, v * 0.55, 0.43), at(u, v, 0.01), r));
    by.leg.push(tube(at(0.09, -0.1, 0.43), at(0.09, 0.1, 0.43), r), tube(at(-0.09, -0.1, 0.43), at(-0.09, 0.1, 0.43), r));
  } else if (kind === 'ghost') {                                                    // clear acrylic
    by.ghost.push(obox(at(0, 0, 0.45), f, [0.44, 0.44, 0.03]));
    by.ghost.push(obox(at(-0.22, 0, 0.72), f, [0.03, 0.42, 0.5], -0.08));
    for (const [u, v] of [[0.2, 0.2], [0.2, -0.2], [-0.2, 0.2], [-0.2, -0.2]]) by.ghost.push(obox(at(u * 1.05, v * 1.05, 0.22), f, [0.035, 0.035, 0.44], u > 0 ? 0.05 : -0.05));
  }
}
/** chrome wire shelving unit: x0..x1 along `ax`, depth d, shelves at the given heights over zf */
function wireShelf(by, a, b, d, zf, H, shelves) {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], n = [-u[1], u[0]];
  const pt = (s, t, z) => [a[0] + u[0] * s + n[0] * t, a[1] + u[1] * s + n[1] * t, zf + z];
  const bays = Math.max(1, Math.round(L / 1.2));
  for (let i = 0; i <= bays; i++) { const s = (L * i) / bays; for (const t of [-d / 2, d / 2]) by.leg.push(tube(pt(s, t, 0), pt(s, t, H), 0.013)); }
  for (const z of shelves) {
    for (const t of [-d / 2, d / 2]) by.leg.push(tube(pt(0, t, z), pt(L, t, z), 0.008));
    for (let s = 0; s <= L + 1e-6; s += 0.05) by.leg.push(tube(pt(s, -d / 2, z), pt(s, d / 2, z), 0.0025));
    for (const t of [-d / 4, 0, d / 4]) by.leg.push(tube(pt(0, t, z - 0.012), pt(L, t, z - 0.012), 0.004));
  }
  return { pt, L };
}
/** stock on a wire shelf, deterministic and sized like the real thing: lever-arch files in colour runs, archive boxes,
 *  books, cartons with labels and the odd stacked box; heavy cartons low, light boxes high. mode 'office' | 'store' */
function shelfStuff(by, sh, d, zs, seed, mode = 'office') {
  let r = seed; const rnd = () => ((r = (r * 9301 + 49297) % 233280) / 233280);
  const alongX = Math.abs(sh.pt(1, 0, 0)[0] - sh.pt(0, 0, 0)[0]) > 0.5;
  const put = (bk, s0, w, t0, dd, z, h) => by[bk].push(box(sh.pt(s0 + w / 2, t0, z + h / 2), alongX ? [w, dd, h] : [dd, w, h]));
  const plan = mode === 'store' ? ['carton', 'carton', 'archive', 'mixed', 'light'] : ['archive', 'binder', 'books', 'archive', 'light'];
  zs.forEach((z0, li) => {
    const gap = li + 1 < zs.length ? zs[li + 1] - z0 : 0.32, hmax = gap - 0.05, z = z0 + 0.008, kind = plan[Math.min(li, plan.length - 1)];
    let s = 0.03 + rnd() * 0.04; const end = sh.L - 0.03;
    const hole = rnd() < 0.45 ? [0.25 + rnd() * (sh.L - 0.9), 0.2 + rnd() * 0.35] : null;   // a part-empty stretch, as in use
    let run = 0, col = 'dark';
    while (s < end) {
      if (hole && s > hole[0] && s < hole[0] + hole[1]) { s = hole[0] + hole[1]; continue; }
      const k = kind === 'mixed' ? (rnd() < 0.5 ? 'carton' : 'archive') : kind;
      if (k === 'binder') {                                                          // 75 mm lever-arch files, 320 x 285
        if (run-- <= 0) { run = 4 + Math.floor(rnd() * 8); const q = rnd(); col = q < 0.45 ? 'dark' : q < 0.75 ? 'bindb' : q < 0.9 ? 'file' : 'bindr'; }
        const w = 0.075; if (s + w > end) break; const h = Math.min(0.32, hmax), dd = Math.min(0.285, d - 0.04);
        put(col, s, w - 0.003, (rnd() - 0.5) * 0.01, dd, z, h);
        put(col === 'file' ? 'dark' : 'file', s + 0.012, w - 0.027, -dd / 2 - 0.0015, 0.003, z + h * 0.45, h * 0.32);   // spine label
        put(col === 'file' ? 'dark' : 'file', s + 0.012, w - 0.027, dd / 2 + 0.0015, 0.003, z + h * 0.45, h * 0.32);
        s += w;
      } else if (k === 'books') {
        const w = 0.018 + rnd() * 0.03; if (s + w > end) break; const h = Math.min(0.2 + rnd() * 0.09, hmax), dd = 0.15 + rnd() * 0.08, q = rnd();
        put(q < 0.35 ? 'dark' : q < 0.55 ? 'file' : q < 0.75 ? 'bindb' : q < 0.88 ? 'box' : 'bindr', s, w, 0, dd, z, h); s += w + (rnd() < 0.1 ? 0.06 : 0.001);
        if (rnd() < 0.04) s += 0.15;
      } else if (k === 'archive') {                                                  // archive boxes end-on, 260 x 250 face
        if (run-- <= 0) { run = 3 + Math.floor(rnd() * 5); col = rnd() < 0.55 ? 'box' : 'file'; }
        const w = 0.26; if (s + w > end) break; const h = Math.min(0.25, hmax), dd = Math.min(0.37, d - 0.04);
        put(col, s, w, (rnd() - 0.5) * 0.02, dd, z, h);
        put(col === 'file' ? 'dark' : 'file', s + 0.08, 0.1, -dd / 2 - 0.0015, 0.003, z + 0.12, 0.07);                 // handle label
        s += w + 0.006 + rnd() * 0.012;
      } else if (k === 'carton' || k === 'light') {                                  // kraft cartons, white label, sometimes a smaller one on top
        const w = k === 'light' ? 0.3 + rnd() * 0.25 : 0.36 + rnd() * 0.26; if (s + w > end) break;
        const h = Math.min(k === 'light' ? 0.12 + rnd() * 0.12 : 0.24 + rnd() * 0.14, hmax), dd = Math.min(d - 0.03, d * (0.8 + rnd() * 0.2));
        const bk = rnd() < 0.82 ? 'box' : 'file'; put(bk, s, w, 0, dd, z, h);
        put(bk === 'file' ? 'box' : 'file', s + w * 0.3, 0.1, -dd / 2 - 0.0015, 0.003, z + h * 0.55, 0.07);
        put(bk === 'file' ? 'box' : 'file', s + w * 0.3, 0.1, dd / 2 + 0.0015, 0.003, z + h * 0.55, 0.07);
        put('tape', s, w, 0, 0.05, z + h, 0.002);                                    // packing tape along the top seam
        if (k === 'carton' && rnd() < 0.35 && hmax - h > 0.16) { const w2 = w * (0.55 + rnd() * 0.3), h2 = Math.min(0.12 + rnd() * 0.1, hmax - h - 0.02);
          put('box', s + (w - w2) * rnd(), w2, 0, dd * 0.85, z + h, h2); }
        s += w + 0.01 + rnd() * 0.03;
      }
      if (kind === 'light' && rnd() < 0.3) s += 0.3;
    }
  });
}
// ---------------------------------------------------------------- room dressing (Surf, 1 Jan 2027: "หลังโต๊ะทำงาน ผจก.และผู้บริหาร ให้มีตู้เก็บเอกสารด้วย
// ใส่ของใช้ต่างๆ และเฟอร์นิเจอร์ที่ควรมีในออฟฟิศให้เหมาะสม ในทุกห้อง"): credenza + tall file cabinet behind every manager / CEO desk,
// desk things, meeting-room TV and notepads, floor plants, printer, water cooler, whiteboard, clock and art, placed on free wall runs
// of the room outlines (fengshui.json) clear of the furniture and the door swings (openings.json).
const WIN = 0.12;                                                                   // room outline -> wall face
function cyl(c, h, r, seg = 18) { const g = new THREE.CylinderGeometry(r, r, h, seg, 1, false).toNonIndexed(); g.translate(c[0], c[2] + h / 2, -c[1]); return g; }
function cone(c, h, r0, r1, seg = 18) { const g = new THREE.CylinderGeometry(r1, r0, h, seg, 1, false).toNonIndexed(); g.translate(c[0], c[2] + h / 2, -c[1]); return g; }
function makeRoomAt(rooms) {
  return (x, y, z) => { const f = z > 3 ? 2 : 1; let best = null, ba = 1e9;
    for (const r of rooms || []) { if (r.fl !== f || r.k === 'yard') continue; const [x0, x1, y0, y1] = r.r;
      if (x < x0 || x > x1 || y < y0 || y > y1) continue; const a = (x1 - x0) * (y1 - y0); if (a < ba) { ba = a; best = r; } }
    return best; };
}
/** wall frame of room r: side 'W' | 'E' | 'S' | 'N'; item from a to a + L along the wall, depth d; pt(s, t, z): s along, t from the depth centre, z over the floor */
function wallFrame(r, side, a, L, d) {
  const [x0, x1, y0, y1] = r.r, fl = r.fl === 2 ? 3.69 : 0.59, fc = faces(r);
  const W = { W: [[fc.W, y0], [0, 1], [1, 0]], E: [[fc.E, y0], [0, 1], [-1, 0]], S: [[x0, fc.S], [1, 0], [0, 1]], N: [[x0, fc.N], [1, 0], [0, -1]] }[side];
  const [o, u, n] = W, alongX = u[0] !== 0;
  const pt = (s, t, z) => [o[0] + u[0] * (a + s) + n[0] * (d / 2 + t), o[1] + u[1] * (a + s) + n[1] * (d / 2 + t), fl + z];
  const rect = () => { const p = pt(0, -d / 2, 0), q = pt(L, d / 2, 0); return [Math.min(p[0], q[0]), Math.max(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[1], q[1])]; };
  return { pt, L, d, alongX, n, u, fl, rect, side, a };
}
const faces = (r) => r._f || { W: r.r[0] + WIN, E: r.r[1] - WIN, S: r.r[2] + WIN, N: r.r[3] - WIN };   // inner wall faces (measured, else outline - WIN)
const wallLen = (r, side) => { const f = faces(r); return side === 'W' || side === 'E' ? f.N - f.S : f.E - f.W; };
/** measure the real inner wall faces of each room: 3 rays per side at 1.2 m from a point near the room centre, median of hits near the outline */
function measureRooms(rooms, meshes) {
  if (!meshes.length) return;
  const rc = new THREE.Raycaster(), ms = meshes.map(m => m.mesh); ms.forEach(m => m.updateMatrixWorld());
  for (const r of rooms) {
    if (r.k === 'yard' || r._f) continue;
    const [x0, x1, y0, y1] = r.r, z = (r.fl === 2 ? 3.69 : 0.59) + 1.2, f = faces(r), out = {};
    for (const [side, dir, exp] of [['W', [-1, 0], x0], ['E', [1, 0], x1], ['S', [0, -1], y0], ['N', [0, 1], y1]]) {
      const hits = [];
      for (const q of [0.25, 0.5, 0.75]) {
        const o = dir[0] ? [(x0 + x1) / 2, y0 + (y1 - y0) * q] : [x0 + (x1 - x0) * q, (y0 + y1) / 2];
        const far = dir[0] ? Math.abs(exp - o[0]) + 0.4 : Math.abs(exp - o[1]) + 0.4;
        rc.set(T(o[0], o[1], z), T(dir[0], dir[1], 0).normalize()); rc.far = far;
        const h = rc.intersectObjects(ms, false).find(i => { const p = i.point, v = dir[0] ? p.x : -p.z; return Math.abs(v - exp) < 0.45; });
        if (h) hits.push(dir[0] ? h.point.x : -h.point.z);
      }
      hits.sort((a, b) => a - b); out[side] = hits.length ? hits[hits.length >> 1] - (dir[0] || dir[1]) * 0.005 : f[side];
    }
    r._f = out;
  }
}
function fb(by, k, F, s0, s1, t0, t1, z0, z1) {                                     // box in a wall frame
  const c = F.pt((s0 + s1) / 2, (t0 + t1) / 2, (z0 + z1) / 2), ds = Math.abs(s1 - s0), dt = Math.abs(t1 - t0), dz = z1 - z0;
  by[k].push(box(c, F.alongX ? [ds, dt, dz] : [dt, ds, dz]));
}
function makeOcc(doors) {
  const R = [], W = [];
  for (const d of doors || []) { const fl = d.z0 > 1.5 ? 2 : 1;
    R.push(d.ax === 'y' ? { r: [d.a - 0.1, d.b + 0.1, d.c - 1.0, d.c + 1.0], fl } : { r: [d.c - 1.0, d.c + 1.0, d.a - 0.1, d.b + 0.1], fl }); }
  const hit = (L, r, fl) => L.some(o => o.fl === fl && r[0] < o.r[1] && r[1] > o.r[0] && r[2] < o.r[3] && r[3] > o.r[2]);
  const doorsR = R.slice();
  return { doors: doorsR, R, W, free: (r, fl, wall) => !hit(R, r, fl) && !(wall && hit(W, r, fl)), add: (r, fl, wall) => { R.push({ r, fl }); if (wall) W.push({ r, fl }); },
    addWall: (r, fl) => W.push({ r, fl }), freeWall: (r, fl) => !hit(W, r, fl) && !hit(R.slice(0, (doors || []).length), r, fl) };
}
/** first free run of length L, depth d on the listed walls; prefer 'ends' (corners first) or a number (the along-coordinate of the centre) */
function findRun(occ, r, sides, L, d, { prefer = 'ends', wall = false, hang = false } = {}) {
  const fl = r.fl, fc = faces(r);
  for (const side of sides) {
    const ew = side === 'W' || side === 'E', lo = ew ? fc.S - r.r[2] : fc.W - r.r[0], hi = ew ? fc.N - r.r[2] : fc.E - r.r[0];   // along range, from the outline corner
    if (hi - lo < L + 0.04) continue;
    const cands = [];
    if (typeof prefer === 'number') { for (let k = 0; k <= (hi - lo) / 0.05; k++) for (const sg of [1, -1]) cands.push(prefer - L / 2 + sg * k * 0.05); }
    else if (prefer === 'mid') { for (let k = 0; k <= (hi - lo) / 0.1; k++) for (const sg of [1, -1]) cands.push((lo + hi) / 2 - L / 2 + sg * k * 0.1); }
    else for (let k = 0; k <= (hi - lo) / 0.1; k++) cands.push(lo + 0.02 + k * 0.1, hi - L - 0.02 - k * 0.1);
    for (const a of cands) {
      if (a < lo + 0.02 || a + L > hi - 0.02) continue;
      const F = wallFrame(r, side, a, L, d), rc = F.rect();
      if (hang ? occ.freeWall(rc.map((v, i) => v + (i % 2 ? 0.05 : -0.05)), fl) : occ.free(rc, fl, wall)) return F;
    }
  }
  return null;
}
function leafy(by, base, h, spread, n, seed) {                                      // broad-leaf plant: stems + tilted leaves
  let q = seed; const rnd = () => ((q = (q * 9301 + 49297) % 233280) / 233280);
  for (let i = 0; i < n; i++) {
    const a = rnd() * Math.PI * 2, zz = h * (0.35 + 0.65 * Math.pow(rnd(), 0.7)), rr = spread * (0.25 + 0.75 * rnd()) * (1 - 0.35 * zz / h);
    const p = [base[0] + Math.cos(a) * rr, base[1] + Math.sin(a) * rr, base[2] + zz], f = [Math.cos(a), Math.sin(a)];
    const sz = 0.55 + 0.45 * rnd();
    by.leaf.push(obox(p, f, [0.26 * sz * (spread / 0.35), 0.15 * sz * (spread / 0.35), 0.006], -0.25 + rnd() * 0.9));
    if (i % 3 === 0) by.stem.push(tube([base[0], base[1], base[2]], [p[0] - f[0] * 0.08, p[1] - f[1] * 0.08, p[2] - 0.04], 0.006));
  }
}
function floorPlant(by, c, fl, seed, big = true) {
  const rp = big ? 0.2 : 0.15, hp = big ? 0.42 : 0.32;
  by.pot.push(cone([c[0], c[1], fl], hp, rp * 0.82, rp, 22)); by.soil.push(cyl([c[0], c[1], fl + hp - 0.03], 0.02, rp - 0.02, 22));
  leafy(by, [c[0], c[1], fl + hp - 0.02], big ? 1.25 : 0.8, big ? 0.38 : 0.3, big ? 70 : 44, seed);
}
function deskPlant(by, c, seed) { by.pot.push(cyl(c, 0.09, 0.055, 14)); leafy(by, [c[0], c[1], c[2] + 0.08], 0.2, 0.11, 14, seed); }
function binders(by, F, s0, t, z, n, seed, h = 0.3) {
  let q = seed; const rnd = () => ((q = (q * 9301 + 49297) % 233280) / 233280); let s = s0;
  for (let i = 0; i < n; i++) { const r = rnd(), k = r < 0.5 ? 'dark' : r < 0.8 ? 'bindb' : r < 0.92 ? 'file' : 'bindr';
    fb(by, k, F, s, s + 0.072, t - 0.14, t + 0.14, z, z + h); fb(by, k === 'file' ? 'dark' : 'file', F, s + 0.012, s + 0.06, t + 0.14, t + 0.143, z + h * 0.45, z + h * 0.75); s += 0.075; }
  return s;
}
/** low credenza: black laminate carcass, birch top, lateral file drawers + doors, things on top */
function credenza(by, F, seed) {
  const L = F.L, d = F.d, H = 0.72, t0 = -d / 2, t1 = d / 2;
  fb(by, 'dark', F, 0.03, L - 0.03, t0 + 0.03, t1 - 0.05, 0, 0.06);                  // plinth
  fb(by, 'top', F, 0, L, t0, t1, 0.06, H - 0.025);
  fb(by, 'wood', F, -0.005, L + 0.005, t0, t1 + 0.01, H - 0.025, H);
  const nb = Math.max(2, Math.round(L / 0.5)), bw = L / nb;
  for (let i = 0; i < nb; i++) {
    const s0 = i * bw + 0.004, s1 = (i + 1) * bw - 0.004, lateral = i % 2 === 0;
    const rows = lateral ? [[0.07, 0.385], [0.39, H - 0.03]] : [[0.07, H - 0.03]];
    for (const [za, zb] of rows) {
      fb(by, 'dark', F, s0, s1, t1, t1 + 0.018, za + 0.003, zb - 0.003);
      if (lateral) { const zp = zb - 0.05; fb(by, 'pull', F, (s0 + s1) / 2 - 0.09, (s0 + s1) / 2 + 0.09, t1 + 0.018, t1 + 0.032, zp - 0.006, zp + 0.006); }
      else { const sp = i % 4 === 1 ? s1 - 0.05 : s0 + 0.05; fb(by, 'pull', F, sp - 0.006, sp + 0.006, t1 + 0.018, t1 + 0.032, zb - 0.26, zb - 0.06); }
    }
  }
  const e = binders(by, F, 0.08, -0.04, H, 7, seed);                                  // things on top
  fb(by, 'dark', F, e + 0.005, e + 0.012, -0.16, 0.12, H, H + 0.2);                  // bookend
  const pc = F.pt(L - 0.22, -0.02, H); deskPlant(by, pc, seed + 3);
  fb(by, 'dark', F, L * 0.55, L * 0.55 + 0.2, -0.05, -0.035, H, H + 0.25); fb(by, 'art', F, L * 0.55 + 0.02, L * 0.55 + 0.18, -0.034, -0.03, H + 0.03, H + 0.22);  // photo frame
  fb(by, 'file', F, L * 0.55 + 0.28, L * 0.55 + 0.58, -0.12, 0.1, H, H + 0.035);    // document tray
  fb(by, 'dark', F, L * 0.55 + 0.27, L * 0.55 + 0.59, -0.13, 0.11, H + 0.035, H + 0.045);
}
/** tall file cabinet: doors below, open shelves of binders above */
function tallCabinet(by, F, seed) {
  const L = F.L, d = F.d, H = 1.95, t0 = -d / 2, t1 = d / 2, zd = 0.8;
  fb(by, 'dark', F, 0.03, L - 0.03, t0 + 0.03, t1 - 0.05, 0, 0.06);
  fb(by, 'top', F, 0, 0.02, t0, t1, 0.06, H); fb(by, 'top', F, L - 0.02, L, t0, t1, 0.06, H); fb(by, 'top', F, 0, L, t0, t0 + 0.015, 0.06, H);
  fb(by, 'top', F, 0, L, t0, t1, H - 0.025, H); fb(by, 'top', F, 0, L, t0, t1, 0.06, 0.08);
  for (const z of [zd, zd + 0.38, zd + 0.76]) fb(by, 'top', F, 0.02, L - 0.02, t0, t1, z - 0.02, z);
  for (const [s0, s1, sp] of [[0.02, L / 2 - 0.002, L / 2 - 0.05], [L / 2 + 0.002, L - 0.02, L / 2 + 0.05]]) {
    fb(by, 'dark', F, s0, s1, t1, t1 + 0.018, 0.085, zd - 0.025); fb(by, 'pull', F, sp - 0.006, sp + 0.006, t1 + 0.018, t1 + 0.032, zd - 0.3, zd - 0.1); }
  const sh = { pt: (s, t, z) => F.pt(s, t, z - F.fl + 0), L: L - 0.04 };
  const sh2 = { pt: (s, t, z) => F.pt(0.02 + s, t, z), L: L - 0.04 };
  shelfStuff(by, sh2, d - 0.02, [zd, zd + 0.38, zd + 0.76], seed, 'office'); void sh;
}
function monitor(by, c, f) {
  const m = add([c[0], c[1], c[2] + 0.75], [f[0], f[1], 0], 1.02);
  by.scr.push(obox([m[0], m[1], m[2] + 0.12 + 0.17], f, [0.02, 0.6, 0.34]));
  by.dark.push(obox([m[0], m[1], m[2] + 0.12 + 0.17], f, [0.03, 0.62, 0.36]));
  by.dark.push(tube([m[0] - f[0] * 0.03, m[1] - f[1] * 0.03, m[2]], [m[0] - f[0] * 0.03, m[1] - f[1] * 0.03, m[2] + 0.14], 0.012));
  by.dark.push(obox([m[0], m[1], m[2] + 0.005], f, [0.18, 0.22, 0.01]));
  const k = add([c[0], c[1], c[2] + 0.755], [f[0], f[1], 0], 0.68);
  by.dark.push(obox(k, f, [0.13, 0.42, 0.012]));
  const ms = add(k, [-f[1] * 0.3, f[0] * 0.3, 0]); by.dark.push(obox(ms, f, [0.1, 0.06, 0.02]));     // mouse (right hand)
}
/** things on a desk in front of seat c (floor point), facing f: seeded mix of papers, mug, pen cup, phone, tray, plant */
function deskThings(by, c, f, seed, boss = false) {
  let q = seed; const rnd = () => ((q = (q * 9301 + 49297) % 233280) / 233280);
  const sd = [-f[1], f[0]], zt = c[2] + 0.75 + 0.005;
  const at = (u, v) => [c[0] + f[0] * u + sd[0] * v, c[1] + f[1] * u + sd[1] * v, zt];
  const side = rnd() < 0.5 ? 1 : -1;
  by.file.push(obox(at(0.72, -side * 0.44), [Math.cos(0.2 * side) * f[0] - Math.sin(0.2 * side) * f[1], Math.sin(0.2 * side) * f[0] + Math.cos(0.2 * side) * f[1]], [0.297, 0.21, 0.012 + rnd() * 0.02]).translate(0, 0.008, 0));
  const mg = at(0.62 + rnd() * 0.1, side * 0.42); by.pot.push(cyl(mg, 0.095, 0.04, 14)); by.coffee.push(cyl([mg[0], mg[1], mg[2] + 0.08], 0.004, 0.035, 14));
  by.dark.push(cyl(at(0.95, side * 0.5), 0.1, 0.035, 12));                             // pen cup
  for (let i = 0; i < 3; i++) { const p = at(0.95 + (i - 1) * 0.012, side * 0.5 + (i - 1) * 0.01); by.bindb.push(tube([p[0], p[1], zt + 0.08], [p[0] + 0.01, p[1], zt + 0.16], 0.004)); }
  if (boss || rnd() < 0.5) { const p = at(0.9, -side * 0.5); by.dark.push(obox([p[0], p[1], zt + 0.03], f, [0.2, 0.19, 0.06], 0.25)); }   // desk phone
  if (rnd() < 0.35) deskPlant(by, at(0.95, -side * 0.28), seed + 11);
  if (boss) { const p = at(0.9, side * 0.25); by.file.push(obox([p[0], p[1], zt + 0.03], f, [0.3, 0.24, 0.06])); by.dark.push(obox([p[0], p[1], zt + 0.062], f, [0.31, 0.25, 0.004])); }
}
function printer(by, F) {                                                             // A3 multifunction copier on its base
  const L = F.L, d = F.d, t0 = -d / 2, t1 = d / 2;
  fb(by, 'dev', F, 0, L, t0, t1, 0.02, 0.42); fb(by, 'dark', F, 0.02, L - 0.02, t0 + 0.02, t1 - 0.02, 0, 0.02);
  for (const z of [0.1, 0.26]) fb(by, 'devd', F, 0.03, L - 0.03, t1, t1 + 0.005, z, z + 0.12);
  fb(by, 'dev', F, 0, L, t0, t1, 0.42, 0.9); fb(by, 'devd', F, 0.04, L - 0.04, t1 - 0.02, t1 + 0.004, 0.64, 0.7);     // output slot
  fb(by, 'file', F, 0.1, L - 0.1, t1 - 0.3, t1 - 0.02, 0.655, 0.67);
  fb(by, 'dev', F, 0, L, t0, t1, 0.9, 1.08); fb(by, 'devd', F, 0.02, L - 0.02, t0 + 0.02, t1 - 0.02, 1.08, 1.1);
  fb(by, 'scr', F, L - 0.24, L - 0.04, t1 - 0.12, t1 + 0.02, 1.02, 1.12);             // control panel
}
function cooler(by, F) {                                                              // bottled water dispenser
  const c = F.pt(F.L / 2, 0, 0);
  fb(by, 'pot', F, 0, F.L, -F.d / 2, F.d / 2, 0, 0.98); fb(by, 'devd', F, 0.08, F.L - 0.08, F.d / 2, F.d / 2 + 0.01, 0.62, 0.78);
  for (const s of [0.11, F.L - 0.11]) fb(by, s < 0.2 ? 'bindb' : 'bindr', F, s - 0.02, s + 0.02, F.d / 2, F.d / 2 + 0.05, 0.8, 0.84);
  by.water.push(cyl([c[0], c[1], c[2] + 0.98], 0.36, 0.13, 20)); by.water.push(cone([c[0], c[1], c[2] + 1.34], 0.08, 0.13, 0.04, 20));
}
function whiteboard(by, F) { fb(by, 'pull', F, 0, F.L, -0.01, 0.01, 0.88, 2.02); fb(by, 'board', F, 0.02, F.L - 0.02, 0.01, 0.014, 0.9, 2.0);
  fb(by, 'pull', F, 0.1, F.L - 0.1, 0.0, 0.07, 0.86, 0.885); for (const [s, k] of [[0.3, 'dark'], [0.42, 'bindb'], [0.54, 'bindr']]) fb(by, k, F, s, s + 0.12, 0.03, 0.05, 0.885, 0.905); }
function clock(by, F) { const c = F.pt(F.L / 2, -F.d / 2 + 0.02, 2.2), ax = F.n;
  const g = (r, t, k) => { const h = new THREE.CylinderGeometry(r, r, t, 32, 1, false).toNonIndexed(); h.rotateX(Math.PI / 2);
    if (F.alongX) h.rotateY(0); else h.rotateY(Math.PI / 2); h.translate(c[0] + ax[0] * t / 2, c[2], -(c[1] + ax[1] * t / 2)); by[k].push(h); };
  g(0.17, 0.04, 'dark'); g(0.155, 0.045, 'pot');
  fb(by, 'dark', F, F.L / 2 - 0.006, F.L / 2 + 0.006, -F.d / 2 + 0.045, -F.d / 2 + 0.05, 2.2, 2.31); fb(by, 'dark', F, F.L / 2, F.L / 2 + 0.08, -F.d / 2 + 0.045, -F.d / 2 + 0.05, 2.19, 2.21); }
function artFrame(by, F, z0, h) { fb(by, 'dark', F, 0, F.L, -0.015, 0.015, z0, z0 + h); fb(by, 'file', F, 0.03, F.L - 0.03, 0.015, 0.018, z0 + 0.03, z0 + h - 0.03);
  fb(by, 'art', F, 0.1, F.L - 0.1, 0.018, 0.021, z0 + 0.1, z0 + h - 0.1); fb(by, 'art2', F, 0.1, F.L * 0.45, 0.021, 0.023, z0 + 0.1, z0 + h * 0.55); }
function tvWall(by, F) { const t0 = -F.d / 2; fb(by, 'dark', F, 0, F.L, t0, t0 + 0.05, 1.0, 1.95); fb(by, 'scr', F, 0.012, F.L - 0.012, t0 + 0.05, t0 + 0.053, 1.012, 1.938); }
const LOG = (...a) => { if (typeof window !== 'undefined') (window.S2K_DRESS = window.S2K_DRESS || []).push(a.map(v => (Array.isArray(v) ? v.map(n => +n.toFixed(2)).join(',') : v)).join(' ')); };
function dressRooms(by, { rooms, roomAt, occ, boss, meets, longs }) {
  let seed = 101;
  const ALL = ['W', 'E', 'S', 'N'];
  for (const b of boss) {                                                           // credenza + tall file cabinet behind the desk chair, art above
    const ch = chairsOf(b.parts)[0], r = b.r, side = b.side, WL = wallLen(r, side);
    const L = Math.min(1.8, WL - 0.1), pos = alongOf(r, side, ch.st.c);
    const F = findRun(occ, r, [side], L, 0.45, { prefer: pos, wall: true });
    if (F) { credenza(by, F, seed += 13); occ.add(F.rect(), r.fl, true);
      const A = wallFrame(r, side, F.a + (F.L - 1.0) / 2, 1.0, 0.03); artFrame(by, A, 1.2, 0.7); occ.addWall(A.rect(), r.fl); }
    const order = [side, ...ALL.filter(x => x !== side && x !== { W: 'E', E: 'W', S: 'N', N: 'S' }[side])];
    const T2 = findRun(occ, r, order, 0.9, 0.42, { wall: true });
    if (T2) { tallCabinet(by, T2, seed += 29); occ.add(T2.rect(), r.fl, true); }
  }
  for (const p of meets) {                                                          // TV (+ credenza under it) on the end wall the table points at
    const r = roomAt(p.c[0], p.c[1], p.c[2]); if (!r) continue;
    const along = p.s[1] >= p.s[0], ends = along ? ['S', 'N'] : ['W', 'E'];
    const pos = along ? p.c[0] - r.r[0] : p.c[1] - r.r[2];
    const dd = (side) => { const w = { W: r.r[0], E: r.r[1], S: r.r[2], N: r.r[3] }[side], ax = along ? 1 : 0; let m = 9;   // farther from the room's doors first
      for (const o of occ.doors) if (o.fl === r.fl) { const c = [(o.r[0] + o.r[1]) / 2, (o.r[2] + o.r[3]) / 2];
        if (c[0] > r.r[0] - 1.1 && c[0] < r.r[1] + 1.1 && c[1] > r.r[2] - 1.1 && c[1] < r.r[3] + 1.1) m = Math.min(m, Math.abs(c[ax] - w)); }
      return m + (side === 'E' || side === 'N' ? 0.01 : 0); };
    ends.sort((a, b) => dd(b) - dd(a));
    let done = false;
    for (const side of ends) {
      const C = findRun(occ, r, [side], 1.8, 0.45, { prefer: pos, wall: true });
      if (!C || Math.abs(C.a + 0.9 - pos) > 0.6) continue;
      credenza(by, C, seed += 7); occ.add(C.rect(), r.fl, true);
      const V = wallFrame(r, side, C.a + 0.9 - 0.83, 1.66, 0.06); tvWall(by, V); occ.addWall(V.rect(), r.fl); LOG('tv+credenza', r.k, side, V.rect()); done = true; break;
    }
    if (!done) for (const side of ends) {                                           // no floor room at the ends: wall-hung TV alone
      const V = findRun(occ, r, [side], 1.66, 0.06, { prefer: pos, hang: true });
      if (!V || Math.abs(V.a + 0.83 - pos) > 0.6) continue;
      tvWall(by, V); occ.addWall(V.rect(), r.fl); LOG('tv', r.k, side, V.rect()); break;
    }
  }
  for (const p of longs) {                                                          // plants at both ends of the common-space tables
    const along = p.s[1] >= p.s[0], fl = p.c[2] > 3 ? 3.69 : 0.59, f = p.c[2] > 3 ? 2 : 1;
    for (const sg of [-1, 1]) { const c = along ? [p.c[0], p.c[1] + sg * (p.s[1] / 2 + 0.85)] : [p.c[0] + sg * (p.s[0] / 2 + 0.85), p.c[1]];
      const rc = [c[0] - 0.3, c[0] + 0.3, c[1] - 0.3, c[1] + 0.3]; if (occ.free(rc, f, true)) { floorPlant(by, c, fl, seed += 37, true); occ.add(rc, f, false); } }
  }
  for (const r of rooms) {
    if (!['office', 'mgr', 'exec', 'meet'].includes(r.k)) continue;
    const fl = r.fl === 2 ? 3.69 : 0.59, area = (r.r[1] - r.r[0]) * (r.r[3] - r.r[2]);
    if (area < 6) continue;
    let nP = r.k === 'office' ? (area > 40 ? 3 : 1) : r.k === 'meet' ? 2 : 1;
    const fc = faces(r), e = 0.3;
    for (const [cx, cy] of [[fc.W + e, fc.S + e], [fc.E - e, fc.N - e], [fc.E - e, fc.S + e], [fc.W + e, fc.N - e]]) {   // floor plants in free corners
      if (nP <= 0) break; const rc = [cx - 0.3, cx + 0.3, cy - 0.3, cy + 0.3];
      if (!occ.free(rc, r.fl, true)) continue; floorPlant(by, [cx, cy], fl, seed += 31, r.k !== 'mgr'); occ.add(rc, r.fl, false); nP--;
    }
    if (r.k === 'office' && area > 40) {
      const P = findRun(occ, r, ALL, 0.6, 0.62, { wall: true }); if (P) { printer(by, P); occ.add(P.rect(), r.fl, true); }
      const C = findRun(occ, r, ALL, 0.34, 0.34, { wall: true }); if (C) { cooler(by, C); occ.add(C.rect(), r.fl, true); }
      const B = findRun(occ, r, ALL, 1.8, 0.04, { prefer: 'mid', hang: true }); if (B) { whiteboard(by, B); occ.addWall(B.rect(), r.fl); }
    }
    if ((r.k === 'office' && area > 20) || r.k === 'meet') {
      const K = findRun(occ, r, ALL, 0.36, 0.06, { prefer: 'mid', hang: true }); if (K) { clock(by, K); occ.addWall(K.rect(), r.fl); }
    }
  }
}
/** furniture in the reference style, rebuilt from furniture.json: tops on chrome trestles, office / moulded ply / acrylic chairs,
 *  chrome wire shelving with stock, glass coffee table, monitors, and black linear LED pendants over every work top */
function chairsOf(parts) {
  const seats = parts.filter(p => p.m === 'fabric' && Math.abs(p.s[0] - 0.48) < 0.01 && Math.abs(p.s[1] - 0.48) < 0.01 && p.s[2] < 0.1);
  const backs = parts.filter(p => p.m === 'fabric' && p.s[2] > 0.3 && Math.min(p.s[0], p.s[1]) < 0.1);
  return seats.map(st => {
    let best = null, bd = 9; for (const bk of backs) { const dd = Math.hypot(bk.c[0] - st.c[0], bk.c[1] - st.c[1]); if (dd < bd) { bd = dd; best = bk; } }
    const fx = best ? st.c[0] - best.c[0] : 1, fy = best ? st.c[1] - best.c[1] : 0, L = Math.hypot(fx, fy) || 1;
    return { st, bk: best, f: [fx / L, fy / L], zf: st.c[2] - 0.45 };
  });
}
const backSide = (f) => (f[0] > 0.7 ? 'W' : f[0] < -0.7 ? 'E' : f[1] > 0.7 ? 'S' : f[1] < -0.7 ? 'N' : null);
const alongOf = (r, side, p) => (side === 'W' || side === 'E' ? p[1] - r.r[2] : p[0] - r.r[0]);
function themeFurniture(d, matOpts, rooms, doors) {
  const by = { top: [], wood: [], leg: [], seat: [], screen: [], lamp: [], glow: [], dark: [], ghost: [], glass: [], box: [], file: [], scr: [], bindb: [], bindr: [], tape: [], pull: [],
    leaf: [], stem: [], pot: [], soil: [], coffee: [], dev: [], devd: [], water: [], board: [], art: [], art2: [] };
  const lamps = [];
  const roomAt = makeRoomAt(rooms), occ = makeOcc(rooms ? doors : []), boss = [], meets = [], longs = [];
  const AV = typeof location !== 'undefined' ? new URLSearchParams(location.search).get('avoid') || '' : '';   // render camera eyes: keep 1 m clear
  for (const e of AV.split(';').filter(Boolean)) { const [x, y, z] = e.split(',').map(Number); occ.add([x - 1, x + 1, y - 1, y + 1], z > 3 ? 2 : 1, true); }
  // manager / CEO desks: slide desk + chairs forward so a 450 credenza fits behind the chair (chair centre 0.95 clear of it)
  const sets = d.sets.map(s => {
    let parts = s.parts;
    if (rooms && /^desk .*(Manager|CEO)/.test(s.name)) {
      const ch = chairsOf(parts)[0], side = ch && backSide(ch.f), r = ch && roomAt(ch.st.c[0], ch.st.c[1], ch.st.c[2]);
      if (side && r) {
        const x = ch.st.c[0], y = ch.st.c[1];
        const fc = faces(r), dist = side === 'W' ? x - fc.W : side === 'E' ? fc.E - x : side === 'S' ? y - fc.S : fc.N - y;
        const sh = Math.min(1.0, Math.max(0, 1.42 - dist)), f = ch.f;
        if (sh > 0) parts = parts.map(p => ({ ...p, c: [p.c[0] + f[0] * sh, p.c[1] + f[1] * sh, p.c[2]] }));
        boss.push({ set: s.name, parts, r, side });
      }
    }
    return { ...s, parts };
  });
  for (const s of sets) {                                                           // furniture footprints (+ chair pull-out)
    const P = s.parts; if (!P.length) continue;
    const zmin = Math.min(...P.map(p => p.c[2] - p.s[2] / 2)), m = /shel|store/.test(s.name) ? 0.05 : 0.25;
    occ.add([Math.min(...P.map(p => p.c[0] - p.s[0] / 2)) - m, Math.max(...P.map(p => p.c[0] + p.s[0] / 2)) + m,
      Math.min(...P.map(p => p.c[1] - p.s[1] / 2)) - m, Math.max(...P.map(p => p.c[1] + p.s[1] / 2)) + m], zmin > 3 ? 2 : 1, /shel|store/.test(s.name));
  }
  let seed = 7;
  for (const s of sets) {
    const name = s.name, work = /^(desk|bench|workstation|long|meeting)/.test(name), shelf = /shel/.test(name);
    const parts = s.parts;
    const chairs = chairsOf(parts);
    const used = new Set(chairs.flatMap(c => [c.st, c.bk]));
    const nearChair = (p) => chairs.some(c => Math.hypot(p.c[0] - c.st.c[0], p.c[1] - c.st.c[1]) < 0.36 && p.c[2] < c.st.c[2]);
    // chairs
    const isMgr = /^desk/.test(name) && parts.some(p => p.m === 'walnut');
    chairs.forEach((c, i) => {
      const kind = c.kind = /^(bench|workstation)/.test(name) ? 'office' : isMgr ? (i === 0 ? 'high' : 'ply') : /^desk/.test(name) ? (i === 0 ? 'office' : 'ply')
        : /^long/.test(name) ? 'ply' : /^meeting/.test(name) ? 'meet' : 'ply';
      chair(by, kind, [c.st.c[0], c.st.c[1], c.zf], c.f);
      const seatC = [c.st.c[0], c.st.c[1], c.zf];
      if ((kind === 'office' && /^(bench|workstation|desk)/.test(name) && i === 0) || (kind === 'office' && /^(bench|workstation)/.test(name)) || kind === 'high') {
        monitor(by, seatC, c.f);                                                    // monitor, keyboard, mouse on the desk in front
        if (rooms) deskThings(by, seatC, c.f, seed += 17, kind === 'high' || /^desk .*(Manager|CEO)/.test(name));
      }
      if (rooms && kind === 'meet') {                                               // notepad + pen at every seat, water on every other
        const sd = [-c.f[1], c.f[0]], z = c.zf + 0.755, p = add([c.st.c[0], c.st.c[1], z], [c.f[0], c.f[1], 0], 0.72);
        by.file.push(obox([p[0], p[1], z + 0.004], c.f, [0.297, 0.21, 0.008]));
        by.dark.push(tube([p[0] + sd[0] * 0.14 - c.f[0] * 0.08, p[1] + sd[1] * 0.14 - c.f[1] * 0.08, z + 0.006], [p[0] + sd[0] * 0.15 + c.f[0] * 0.06, p[1] + sd[1] * 0.15 + c.f[1] * 0.06, z + 0.006], 0.004));
        if (i % 2 === 0) { const w = [p[0] - sd[0] * 0.22 + c.f[0] * 0.1, p[1] - sd[1] * 0.22 + c.f[1] * 0.1, z]; by.water.push(cyl(w, 0.2, 0.032, 14)); by.pot.push(cyl([w[0], w[1], z + 0.2], 0.02, 0.016, 10)); }
      }
    });
    if (shelf) {                                                                    // shelf boards -> chrome wire shelving with stock
      const boards = parts.filter(p => p.s[2] <= 0.05), zf = Math.min(...parts.map(p => p.c[2] - p.s[2] / 2));
      const b = boards.reduce((m, p) => (Math.max(p.s[0], p.s[1]) > Math.max(m.s[0], m.s[1]) ? p : m), boards[0]);
      if (b) {
        const along = b.s[0] >= b.s[1], L = Math.max(b.s[0], b.s[1]), D = Math.min(b.s[0], b.s[1]);
        const A = along ? [b.c[0] - L / 2, b.c[1]] : [b.c[0], b.c[1] - L / 2], B = along ? [b.c[0] + L / 2, b.c[1]] : [b.c[0], b.c[1] + L / 2];
        const zs = [0.12, 0.55, 0.98, 1.41, 1.84];
        const sh = wireShelf(by, A, B, D, zf, 1.95, zs); shelfStuff(by, sh, D, zs, Math.round(b.c[0] * 100 + b.c[1] * 7), /^store/.test(name) ? 'store' : 'office');
      }
      continue;
    }
    if (/^store/.test(name)) {                                                      // store room racks: same wire shelving
      for (const b of parts.filter(p => p.s[2] <= 0.05 && Math.max(p.s[0], p.s[1]) > 1)) {
        const along = b.s[0] >= b.s[1], L = Math.max(b.s[0], b.s[1]), D = Math.min(b.s[0], b.s[1]);
        const zf = b.c[2] - 0.0; const z0 = zf - Math.floor((zf - 0.59) / 3.1) * 0; void z0;
        const fl = b.c[2] >= 3.62 ? 3.69 : 0.59;
        if (b.c[2] - fl > 0.3) continue;                                            // one unit per footprint: use the lowest board
        const A = along ? [b.c[0] - L / 2, b.c[1]] : [b.c[0], b.c[1] - L / 2], B = along ? [b.c[0] + L / 2, b.c[1]] : [b.c[0], b.c[1] + L / 2];
        const zs = [0.15, 0.6, 1.05, 1.5, 1.95];
        const sh = wireShelf(by, A, B, D, fl, 2.1, zs); shelfStuff(by, sh, D, zs, Math.round(b.c[0] * 31 + b.c[1] * 3), 'store');
      }
      continue;
    }
    if (/sofa/.test(name)) {                                                        // black leather sofa on chrome; glass coffee table on a black X base
      for (const p of parts) {
        if (p.m === 'fabric') { by.seat.push(box(p.c, p.s)); continue; }
        if (p.m === 'oak') { by.glass.push(box([p.c[0], p.c[1], p.c[2]], [p.s[0], p.s[1], 0.015])); continue; }
        if (p.m === 'frame') { const zt = p.c[2] + p.s[2] / 2, zb = p.c[2] - p.s[2] / 2, hx = p.s[0] / 2 - 0.05, hy = p.s[1] / 2 - 0.05;
          by.dark.push(box([p.c[0], p.c[1], p.c[2]], [0.05, 0.05, p.s[2]]));
          by.dark.push(tube([p.c[0] - hx, p.c[1] - hy, zb + 0.02], [p.c[0] + hx, p.c[1] + hy, zb + 0.02], 0.022), tube([p.c[0] - hx, p.c[1] + hy, zb + 0.02], [p.c[0] + hx, p.c[1] - hy, zb + 0.02], 0.022));
          by.dark.push(tube([p.c[0] - hx, p.c[1] - hy, zt - 0.02], [p.c[0] + hx, p.c[1] + hy, zt - 0.02], 0.015), tube([p.c[0] - hx, p.c[1] + hy, zt - 0.02], [p.c[0] + hx, p.c[1] - hy, zt - 0.02], 0.015)); }
      }
      continue;
    }
    for (const p of parts) {
      if (used.has(p)) continue;
      if (p.m === 'frame' && nearChair(p)) continue;                                // old chair stems and legs
      const isTop = work && (p.m === 'desk' || p.m === 'walnut' || p.m === 'oak') && p.s[2] <= 0.05;
      if (work && p.m === 'frame' && p.s[2] >= 0.6) continue;                       // old slab/post desk legs
      if (!isTop) { by[p.m === 'frame' ? 'leg' : p.m === 'fabric' || p.m === 'sofa' ? 'seat' : p.m === 'screen' ? 'screen' : 'top'].push(box(p.c, p.s)); continue; }
      const glassTop = false;                                                         // both meeting rooms: black top on chrome trestles
      if (/^meeting/.test(name) && Math.max(p.s[0], p.s[1]) > 2) meets.push(p);
      if (/^long/.test(name) && Math.max(p.s[0], p.s[1]) > 2) longs.push(p);
      if (glassTop) by.glass.push(box([p.c[0], p.c[1], p.c[2] + 0.005], [p.s[0], p.s[1], 0.015]));
      else { by.wood.push(box([p.c[0], p.c[1], p.c[2] - 0.003], [p.s[0], p.s[1], p.s[2] - 0.006])); by.top.push(box([p.c[0], p.c[1], p.c[2] + p.s[2] / 2 - 0.003], [p.s[0] + 0.002, p.s[1] + 0.002, 0.006])); }
      const [cx, cy, cz] = p.c, along = p.s[1] >= p.s[0], Ln = Math.max(p.s[0], p.s[1]), W = Math.min(p.s[0], p.s[1]);
      const P = (u, v, z) => (along ? [cx + v, cy + u, z] : [cx + u, cy + v, z]);
      const z0 = cz - p.s[2] / 2 - 0.005, zf = z0 - 0.72, r = 0.011;
      if (glassTop) {                                                               // black X bases under the glass
        const n = Math.max(2, Math.round(Ln / 1.6)); for (let i = 0; i < n; i++) { const u = -Ln / 2 + 0.4 + (i * (Ln - 0.8)) / (n - 1), h = W / 2 - 0.12;
          by.dark.push(tube(P(u - 0.25, -h, zf), P(u + 0.25, h, z0 - 0.005), 0.02), tube(P(u - 0.25, h, zf), P(u + 0.25, -h, z0 - 0.005), 0.02)); }
      } else {
        const ue = Ln / 2 - 0.12, ax = along ? [0, 1] : [1, 0], vx = along ? [1, 0] : [0, 1];
        // the desk's own chair: an office chair facing this top across its long edge -> a fixed 3-drawer filing pedestal on its right
        const me = /^(desk|bench|workstation)/.test(name) && Ln >= 0.9 ? chairs.find(c => (c.kind === 'office' || c.kind === 'high') && Math.hypot(c.st.c[0] - cx, c.st.c[1] - cy) < 1.3
          && (cx - c.st.c[0]) * c.f[0] + (cy - c.st.c[1]) * c.f[1] > 0.3 && Math.abs(c.f[0] * vx[0] + c.f[1] * vx[1]) > 0.7) : null;
        let pu = 0;
        if (me) {
          const vs = Math.sign((me.st.c[0] - cx) * vx[0] + (me.st.c[1] - cy) * vx[1]) || -1;
          pu = Math.sign(me.f[1] * ax[0] - me.f[0] * ax[1]) || 1;                     // chair's right hand
          const pw = 0.42, pd = Math.min(0.6, W - 0.1), uc = pu * (Ln / 2 - 0.02 - pw / 2), vf = vs * (W / 2 - 0.03), vc = vf - vs * pd / 2;
          const zt = z0 - 0.004, zb = zf + 0.03, H = zt - zb;
          const B3 = (u, v, z, du, dv, dz) => box(P(u, v, z), along ? [dv, du, dz] : [du, dv, dz]);
          by.top.push(B3(uc, vc, zb + H / 2, pw, pd, H));                                // black laminate carcass
          by.dark.push(B3(uc, vc, zf + 0.015, pw - 0.04, pd - 0.06, 0.03));             // recessed plinth
          let zc = zt - 0.012;
          for (const hd of [0.13, 0.17, H - 0.13 - 0.17 - 0.03]) {                      // pencil, box and file drawer fronts
            by.dark.push(B3(uc, vf + vs * 0.009, zc - hd / 2, pw - 0.012, 0.018, hd - 0.004));
            const zp = zc - 0.035, vp = vf + vs * 0.04;
            by.pull.push(tube(P(uc - 0.08, vp, zp), P(uc + 0.08, vp, zp), 0.0055));
            for (const du of [-0.07, 0.07]) by.pull.push(tube(P(uc + du, vf + vs * 0.018, zp), P(uc + du, vp, zp), 0.004));
            zc -= hd;
          }
        }
        for (const u of [-ue, ue]) {
          if (pu && Math.sign(u) === pu) continue;                                  // the pedestal carries this end                                                // trapezoid end frames
          const vb = W / 2 - 0.05, vt = W / 2 - 0.14;
          by.leg.push(tube(P(u, -vb, zf), P(u, -vt, z0), r), tube(P(u, vb, zf), P(u, vt, z0), r), tube(P(u, -vt, z0 - 0.01), P(u, vt, z0 - 0.01), r),
            tube(P(u, -vb + 0.04, zf + 0.16), P(u, vb - 0.04, zf + 0.16), r * 0.8));
        }
        if (!pu) by.leg.push(tube(P(-ue, 0, zf + 0.16), P(ue, 0, z0 - 0.02), r * 0.8), tube(P(-ue, 0, z0 - 0.02), P(ue, 0, zf + 0.16), r * 0.8));
        else by.leg.push(tube(P(-pu * ue, 0, z0 - 0.02), P(pu * (Ln / 2 - 0.44), 0, z0 - 0.02), r * 0.8));   // top rail into the pedestal
      }
      if (Ln >= 0.7) {                                                              // pendant: 50 x 60 bar on wires, 2.17 m over the floor, warm strip under it
        const zl = zf + 2.17, l = Math.min(Ln - 0.04, 2.4);
        by.lamp.push(box(P(0, 0, zl + 0.03), along ? [0.05, l, 0.06] : [l, 0.05, 0.06]));
        by.glow.push(box(P(0, 0, zl - 0.002), along ? [0.03, l - 0.02, 0.004] : [l - 0.02, 0.03, 0.004]));
        for (const u of [-l / 2 + 0.15, l / 2 - 0.15]) by.lamp.push(box(P(u, 0, zl + 0.06 + 0.45), [0.004, 0.004, 0.9]));
        lamps.push({ p: P(0, 0, zl - 0.02), l, along });
      }
    }
  }
  if (rooms) dressRooms(by, { rooms, roomAt, occ, boss, meets, longs });
  const grp = new THREE.Group(), mats = {};
  for (const [k, list] of Object.entries(by)) {
    if (!list.length) continue;
    const g = mergeGeometries(list.map(plain));
    let m;
    if (k === 'glow' || k === 'scr') m = new THREE.MeshBasicMaterial(Object.assign({ color: k === 'glow' ? 0xffd8a8 : 0x9fb4c8 }, matOpts));
    else if (k === 'ghost' || k === 'glass') m = new THREE.MeshStandardMaterial(Object.assign({ color: k === 'ghost' ? 0xeef3f5 : 0xd8e6e4, roughness: 0.05, metalness: 0,
      transparent: true, opacity: k === 'ghost' ? 0.16 : 0.3, depthWrite: false, side: THREE.DoubleSide }, matOpts));
    else m = new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.6, metalness: 0 }, matOpts));
    m.name = 'f_' + k; mats[k] = m; const me = new THREE.Mesh(g, m); me.castShadow = !['glow', 'scr', 'ghost', 'glass'].includes(k); me.receiveShadow = true;
    me.userData.furn = { m: k, n: d.sets.length }; grp.add(me);
  }
  return { grp, mats, lamps };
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
  const NEWFUR = qs.has('newfur');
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
  function attachFurniture(origGroup, data, matOpts = {}, doors = null) {
    if (!data || !origGroup) return;
    try { measureRooms(rooms, meshes); } catch (e) { console.warn('measureRooms', e); }
    const { grp, mats, lamps } = themeFurniture(data, matOpts, rooms, doors || []);
    FUR = { origMeshes: [...origGroup.children], grp, mats, lamps }; origGroup.add(grp); paintFurniture();
  }
  function paintFurniture() {
    if (!FUR) return;
    const on = cur !== 'orig' || NEWFUR; FUR.grp.visible = on; FUR.origMeshes.forEach(m => m.visible = !on);
    if (!on) return;
    const pid = cur === 'orig' ? 'raw' : cur;            // ?newfur: original building colours with the new furniture (raw palette)
    const p = PALETTES[pid], M = FUR.mats;
    const set = (k, hex, r, mt) => { if (M[k]) { M[k].color.set(hex); if (r != null) M[k].roughness = r; if (mt != null) M[k].metalness = mt; } };
    set('top', get(pid, 'furn.top'), 0.5, 0); set('wood', get(pid, 'furn.wood'), 0.55, 0); set('screen', get(pid, 'furn.screen'), 0.8, 0);
    const leg = new THREE.Color(get(pid, 'furn.leg')), chrome = leg.getHSL({}).l > 0.5;
    set('leg', get(pid, 'furn.leg'), chrome ? 0.28 : 0.5, chrome ? 0.55 : 0.3); set('seat', get(pid, 'furn.seat'), 0.42, 0);
    set('lamp', p.lamp, 0.5, 0.2); if (M.glow) M.glow.color.set(p.glow);
    set('dark', '#1c1d1f', 0.45, 0.2); set('box', '#c7a983', 0.85, 0); set('file', '#e9e6df', 0.7, 0);
    set('bindb', '#2b3a52', 0.5, 0); set('bindr', '#7a2f2a', 0.5, 0); set('tape', '#b08a58', 0.3, 0); set('pull', '#cfd2d4', 0.3, 0.8);
    set('leaf', '#3d5a2c', 0.55, 0); set('stem', '#4a3b2a', 0.7, 0); set('pot', '#eceae4', 0.35, 0); set('soil', '#3a2e24', 0.95, 0); set('coffee', '#4a2c18', 0.2, 0);
    set('dev', '#dcdcd8', 0.45, 0); set('devd', '#3a3c3f', 0.5, 0); set('water', '#a8c8dc', 0.1, 0); set('board', '#f6f6f3', 0.15, 0); set('art', '#b9a68a', 0.85, 0); set('art2', '#5d6b73', 0.85, 0);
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
  /** render mode: a warm spot under each of the n pendants nearest to `near` (three coords) */
  function pendantLights(scene, near, n = 12, I = 4.5) {
    if (!FUR) return [];
    const L = FUR.lamps.map(l => ({ l, v: T(...l.p) })).sort((a, b) => a.v.distanceTo(near) - b.v.distanceTo(near)).slice(0, n);
    return L.map(({ v }) => { const s = new THREE.SpotLight(0xffe2bf, I, 6, 1.15, 0.9, 2); s.position.copy(v); s.target.position.copy(v).add(new THREE.Vector3(0, -2, 0));
      scene.add(s, s.target); return s; });
  }
  return { register, addSteel, attachFurniture, apply, mountUI, warmLights, pendantLights, get current() { return cur; } };
}
/** rooms key of a model folder: model_c -> C ... model_f has D's layout; the original model -> O */
export const roomsKey = (opt) => ({ C: 'C', D: 'D', E: 'E', F: 'D' }[(opt || '').toUpperCase()] || 'O');
