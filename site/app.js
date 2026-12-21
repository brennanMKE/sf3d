{
const $ = id => document.getElementById(id), V3 = THREE.Vector3;
// Floorplan.png pixels -> metres, the same mapping as sf3d.py (three.js is Y up, north = -Z)
const S = 0.3048 / 13.15, X = px => (px - 313) * S, Z = py => (py - 1491.5) * S;
const EYE = 1.6, BODY = 0.2;

// ---------- scene ----------
const canvas = $('view');
const gl = new THREE.WebGLRenderer({ canvas, antialias: true });
gl.shadowMap.enabled = true;
gl.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
scene.background = new THREE.Color('#cfe0ee');
scene.add(new THREE.HemisphereLight('#ffffff', '#c9c2b8', 2.1));
const sun = new THREE.DirectionalLight('#fff3dd', 1.9);
sun.position.set(-6, 26, 6);
sun.target.position.set(5, 0, -13);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
Object.assign(sun.shadow.camera, { left: -18, right: 18, top: 18, bottom: -18, near: 1, far: 60 });
scene.add(sun, sun.target);

const COLOR = { floor: '#c9c4bb', perimeter_walls: '#f3f1ec', interior_walls: '#ffffff', kitchen_wall: '#ffffff',
  mezzanine_floor: '#c49a6c', mezzanine_wall: '#ffffff', stair: '#c49a6c', glazing: '#a9d3e6', doors: '#b98b5e', big_restroom_door: '#ffffff', shop_door_frames: '#ffffff', shop_door_glass: '#a9d3e6', storefront_glass: '#a9d3e6', storefront_frame: '#3d4148', front_door_glass: '#a9d3e6',
  front_door_frame: '#3d4148', gate_housing: '#8d939b', security_gate: '#b4bac1',
  closet_shelf: '#c9a57a', closet_paint_cans: '#c3c8cd', closet_supplies: '#d9853b', closet_trash_bin: '#3c5147', fixtures: '#e4e8ea' };
const mesh = {}, solid = [], ground = [];
const lineMat = new THREE.LineBasicMaterial({ color: '#4a4658', transparent: true, opacity: .55 });
for (const [name, m] of Object.entries(window.MODEL)) {
  const g = new THREE.BufferGeometry(), p = new Float32Array(m.v.length);
  for (let i = 0; i < p.length; i += 3) { p[i] = m.v[i] / 1000; p[i + 1] = m.v[i + 2] / 1000; p[i + 2] = -m.v[i + 1] / 1000; }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  g.setIndex(m.t);
  const flat = g.toNonIndexed(); flat.computeVertexNormals();
  const area = name.startsWith('area_'), equip = name.startsWith('equip_'), glass = /glazing|glass/.test(name);
  const mat = new THREE.MeshLambertMaterial({ color: COLOR[name] || (equip ? '#7568f5' : '#b9b2ff'), side: THREE.DoubleSide,
    transparent: glass, opacity: glass ? .3 : 1, depthWrite: !glass });
  const o = mesh[name] = new THREE.Mesh(flat, mat);
  o.castShadow = !glass && !area && !/perimeter|storefront|gate|ceiling/.test(name);   // indoors is lit evenly, so the mural is not half in shade o.receiveShadow = !glass;
  o.add(new THREE.LineSegments(new THREE.EdgesGeometry(flat, 25), lineMat));
  scene.add(o);
  if (/wall|equip|glazing|fixtures|storefront|gate|closet/.test(name)) solid.push(o);
  if (/^floor|mezzanine_floor|stair/.test(name)) ground.push(o);
}
const street = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), new THREE.MeshLambertMaterial({ color: '#a9abb0' }));
street.rotation.x = -Math.PI / 2; street.position.set(5, -.16, -13); scene.add(street);
ground.push(street);                      // so you can walk in from the sidewalk
// ceiling, only for the indoor views
const box = new THREE.Box3().setFromObject(mesh.floor);
const roof = new THREE.Mesh(mesh.floor.geometry, new THREE.MeshBasicMaterial({ color: '#e9e6df', side: THREE.DoubleSide }));
roof.position.y = 4.8768 + .1524; scene.add(roof);

// Images come through fetch and a blob: a sandboxed page (a claude.ai artifact) may not use them in WebGL otherwise.
async function loadTexture(file) {
  const res = await fetch(file); if (!res.ok) throw new Error(file + ' ' + res.status);
  const url = URL.createObjectURL(await res.blob());
  try { const t = await new THREE.TextureLoader().loadAsync(url); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
  finally { URL.revokeObjectURL(url); }
}

// ---------- tile ceiling: 2 ft grid, only for the indoor views ----------
const ceiling = [mesh.tile_ceiling, mesh.ceiling_fascia];
{ const c = document.createElement('canvas'), k = c.getContext('2d'); c.width = c.height = 128;
  k.fillStyle = '#efece5'; k.fillRect(0, 0, 128, 128);
  k.fillStyle = '#dedad1'; for (let i = 0; i < 260; i++) k.fillRect(i * 73 % 127, i * 41 % 125, 1 + i % 2, 1);
  k.strokeStyle = '#c9c5bb'; k.lineWidth = 5; k.strokeRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
  const p = mesh.tile_ceiling.geometry.attributes.position, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { uv[i * 2] = p.getX(i) / .6096; uv[i * 2 + 1] = p.getZ(i) / .6096; }
  mesh.tile_ceiling.geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  mesh.tile_ceiling.material = new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide });
}
const showCeiling = on => { roof.visible = on; ceiling.forEach(o => o.visible = on); };

// ---------- mural on the Fab Lab wall (made by tools/mural.py) ----------
const mural = new THREE.Group(); scene.add(mural);
{ const left = X(313), w = X(452.6) - left, h = new THREE.Box3().setFromObject(mesh.interior_walls).max.y;
  mural.position.set(left, 0, Z(1110.9));
  // Pieces start in plain colours and take the artwork once it loads (never on file:// pages, where browsers refuse it)
  const image = (file, use) => location.protocol === 'file:' || loadTexture('mural/' + file).then(use).catch(e => console.warn(e));
  const faces = [];
  image('art.jpg', t => {
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / w, 1 / h);      // outlines are in metres
    const art = new THREE.MeshLambertMaterial({ map: t });
    faces.forEach(o => { o.material = [art, o.material[1]]; });
  });
  image('paint.webp', t => {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: t, transparent: true, depthWrite: false }));
    p.position.set(w / 2, h / 2, .003); p.receiveShadow = true; mural.add(p);
  });
  const path = (P2, flat) => { const s = new P2(); for (let i = 0; i < flat.length; i += 2) s[i ? 'lineTo' : 'moveTo'](flat[i] * w, (1 - flat[i + 1]) * h); return s; };
  for (const piece of window.MURAL) {
    const shape = path(THREE.Shape, piece.outline); shape.holes = piece.holes.map(q => path(THREE.Path, q));
    const side = new THREE.MeshLambertMaterial({ color: piece.edge });
    const o = new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: .014 * piece.layer, bevelEnabled: false }), [side, side]);
    o.position.z = .004; o.receiveShadow = true; mural.add(o); faces.push(o);
  }
}

// ---------- security gate: slides up into its housing and is clipped there ----------
const gate = mesh.security_gate, GATE_TOP = new THREE.Box3().setFromObject(gate).max.y;
const gateCut = [new THREE.Plane(new V3(0, -1, 0), GATE_TOP + .02)];
gl.localClippingEnabled = true;
Object.assign(gate.material, { clippingPlanes: gateCut, clipShadows: true });
gate.children[0].material = lineMat.clone(); gate.children[0].material.clippingPlanes = gateCut;
let gateShut = false, gateLift = GATE_TOP - .08;      // the bottom slat stays in view
gate.position.y = gateLift;
function setGate(shut) { gateShut = shut; $('gate').textContent = shut ? 'Open gate' : 'Close gate'; }
function moveGate(dt) {
  const want = gateShut ? 0 : GATE_TOP - .08; if (gateLift === want) return;
  const d = 1.1 * dt; gateLift = Math.abs(want - gateLift) <= d ? want : gateLift + Math.sign(want - gateLift) * d;
  gate.position.y = gateLift; sun.shadow.needsUpdate = true;
}

// ---------- name signs ----------
const SIGNS = [['Sewing', 430, 752, 1.5], ['Wood shop', 368, 890, 1.5], ['Fab lab', 380, 1038, 1.5], ['Machine shop', 563, 856, 1.5],
  ['Electronics', 751, 1407, 1.5], ['Riso', 334, 1261, 1.45], ['Laser', 339, 1378, 1.45], ['Knitting machine', 496, 1307, 1.6],
  ['Marble table', 590, 1169, 1.3], ['TV', 738, 1249, 2.2], ['Chair storage', 711, 1103, 1.6], ['Loom', 404, 540, 4.2], ['Kitchen', 612, 1100, 1.7], ['Trash and paint', 512, 1462, 1.85]];
const signs = new THREE.Group(); scene.add(signs);
for (const [text, px, py, y] of SIGNS) {
  const c = document.createElement('canvas'), k = c.getContext('2d'), f = '800 64px Archivo, Helvetica, Arial, sans-serif';
  k.font = f; c.width = Math.ceil(k.measureText(text).width) + 56; c.height = 100;
  k.fillStyle = '#2a12e8'; k.beginPath(); k.roundRect(0, 0, c.width, 100, 14); k.fill();
  k.font = f; k.fillStyle = '#fff'; k.textBaseline = 'middle'; k.fillText(text, 28, 54);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t }));
  s.userData = { w: c.width / 100, y }; s.position.set(X(px), y + .25, Z(py)); signs.add(s);
}
const signSize = (h, lift) => signs.children.forEach(s => { s.scale.set(h * s.userData.w, h, 1); s.position.y = s.userData.y + .25 + lift; s.material.depthTest = !lift; });

// ---------- walking ----------
const cam = new THREE.PerspectiveCamera(68, 1, .05, 200);
cam.rotation.order = 'YXZ';
const ray = new THREE.Raycaster(), DOWN = new V3(0, -1, 0);
function groundAt(x, z, from) {           // highest floor, stair tread or mezzanine at or below "from"
  ray.set(new V3(x, from, z), DOWN); ray.far = 20;
  const h = ray.intersectObjects(ground, false)[0];
  return h ? h.point.y : null;
}
function blocked(x, z, feet, dx, dz) {
  const d = Math.hypot(dx, dz); if (!d) return false;
  const u = new V3(dx / d, 0, dz / d); ray.far = d + BODY;
  for (const h of [.35, 1, 1.6]) for (const side of [-.14, 0, .14]) {
    ray.set(new V3(x - u.z * side, feet + h, z + u.x * side), u);
    if (ray.intersectObjects(solid, false).length) return true;
  }
  return false;
}
const me = { x: X(420), z: Z(1390), feet: 0, eye: EYE, yaw: 0, pitch: 0 };
function step(dx, dz) {
  for (const [ax, az] of [[dx, 0], [0, dz]]) {
    if (blocked(me.x, me.z, me.feet, ax, az)) continue;
    const g = groundAt(me.x + ax, me.z + az, me.feet + .5);
    if (g === null || g < me.feet - .5) continue;      // no falling off the stair or out of the suite
    me.x += ax; me.z += az; me.feet = g;
  }
}

// ---------- tour: [px, py, stop name, look-at px, look-at py, pitch]; it holds still at each stop, facing the look-at point ----------
// Between stops the view turns once, straight from one subject to the next, whatever way the path bends.
const HOLD = 3, PACE = 1.1, TURN = 40;   // seconds, metres a second, degrees a second (averages)
const ROUTE = [
  [399, 1550, 'Front door', 404, 1300],
  [450, 1505], [456, 1461, 'Trash closet', 503, 1455], [450, 1505], [399, 1500], [399, 1440], [405, 1395],
  [408, 1366, 'Main room', 520, 1130], [383, 1290, 'Mural', 383, 1110], [448, 1373], [470, 1397],
  [600, 1390, 'Electronics', 760, 1405],
  [640, 1300, 'TV corner', 745, 1245],
  [590, 1250, 'Marble table', 590, 1168],
  [495, 1200], [490, 1090],
  [548, 1092], [558, 1097, 'Kitchen', 645, 1094], [548, 1092], [490, 1085],
  [449, 1078], [420, 1068, 'Fab lab', 380, 1038], [449, 1078], [482, 1070], [484, 965],
  [443, 945], [415, 925, 'Wood shop', 372, 888], [443, 945], [478, 935],
  [513.5, 938], [540, 915, 'Machine shop', 566, 852], [513.5, 938], [475, 920],
  [448, 812, 'Sewing', 428, 720], [400, 730],
  [340, 712], [340, 640], [340, 588],
  [336, 574, 'Mezzanine and loom', 410, 533, -.3]];
const D = Math.PI / 180, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), ease = t => t * t * (3 - 2 * t);
const heading = (a, b) => Math.atan2(-(b.x - a.x), -(b.z - a.z));
const keys = ROUTE.map(([px, py, name, lx, ly, pitch = -.06]) => ({ x: X(px), z: Z(py), name, pitch, look: name && { x: X(lx), z: Z(ly) } }));
const legs = [], stops = []; let T = 0;
{ let yaw = heading(keys[0], keys[0].look), from = keys[0], path = [];
  for (const k of keys) {
    path.push(k); if (!k.name) continue;
    const cum = [0]; for (let i = 1; i < path.length; i++) cum.push(cum[i - 1] + Math.hypot(path[i].x - path[i - 1].x, path[i].z - path[i - 1].z));
    const turn = wrap(heading(k, k.look) - yaw), len = cum[cum.length - 1];
    if (len) { const d = Math.max(len / PACE, Math.abs(turn) / (TURN * D)); legs.push({ t: T, d, path, cum, y0: yaw, y1: yaw + turn, p0: from.pitch, p1: k.pitch }); T += d; }
    yaw += turn; stops.push({ name: k.name, t: T });
    legs.push({ t: T, d: HOLD, path: [k, k], cum: [0, 0], y0: yaw, y1: yaw, p0: k.pitch, p1: k.pitch, name: k.name }); T += HOLD;
    from = k; path = [k];
  }
}
let tourT = 0, playing = !matchMedia('(prefers-reduced-motion: reduce)').matches, tourFeet = 0;
function tourPose(t) {
  let l = legs[0]; for (const q of legs) if (q.t <= t) l = q;
  const u = ease(Math.min(1, (t - l.t) / l.d)), at = u * l.cum[l.cum.length - 1];
  let i = 1; while (i < l.path.length - 1 && l.cum[i] < at) i++;
  const a = l.path[i - 1], b = l.path[i], e = (at - l.cum[i - 1]) / (l.cum[i] - l.cum[i - 1] || 1);
  const x = a.x + (b.x - a.x) * e, z = a.z + (b.z - a.z) * e;
  const up = z < Z(640) && t > T * .6;                // on the stair or mezzanine
  const g = groundAt(x, z, up ? 2.7 : t > T * .6 && z < Z(697) ? 1.6 : .4);
  return { x, z, feet: g ?? -.15, yaw: l.y0 + (l.y1 - l.y0) * u, pitch: l.p0 + (l.p1 - l.p0) * u, name: l.name };
}

// ---------- intro: the floor plan lies flat, rises into the model, then the camera swings to the door ----------
const PLAN = { x0: 140, y0: 280, x1: 1040, y1: 1500 };     // the part of Floorplan.png in plan.png
const INTRO = { rise: 2.4, risen: 5, swing: 4.2, end: 10 }; // seconds
const at = (t, a, b) => ease(Math.min(1, Math.max(0, (t - a) / (b - a)))), mix = (a, b, u) => a + (b - a) * u;
const SKY = scene.background.clone(), PAPER = new THREE.Color('#ffffff'), INK = new THREE.Color('#4d4d4d');
const inked = ['perimeter_walls', 'interior_walls', 'kitchen_wall'].map(n => ({ m: mesh[n].material, c: mesh[n].material.color.clone() }));
let introT = 0, paper = null;
function introFrame(dt) {
  introT = Math.min(INTRO.end, introT + dt);
  const t = introT, up = Math.max(.001, at(t, INTRO.rise, INTRO.risen)), fade = at(t, INTRO.rise, INTRO.risen - 1),
    world = at(t, INTRO.risen - 1, INTRO.risen + .6);     // sky and street arrive once the paper is gone
  // the drawing becomes the model
  for (const o of Object.values(mesh)) { o.visible = t > INTRO.rise; o.scale.y = up; }
  mural.visible = t > INTRO.rise; mural.scale.y = up;
  gate.position.y = gateLift * up; sun.shadow.needsUpdate = up < 1 || t < INTRO.risen + .2;
  for (const { m, c } of inked) m.color.lerpColors(INK, c, at(t, INTRO.rise + .5, INTRO.risen));
  paper.material.opacity = 1 - fade; paper.visible = fade < 1;
  scene.background.lerpColors(PAPER, SKY, world);
  street.material.opacity = world; street.visible = world > 0;
  // the camera: straight down with almost no perspective, then a swing round to the front door
  const u = Math.max(0, (t - INTRO.swing) / (INTRO.end - INTRO.swing)), w = at(u, .45, 1), door = tourPose(0);
  const wide = innerWidth / innerHeight, fov = mix(5, 45, at(t, INTRO.rise, INTRO.risen));
  const r = Math.max(30, 22 / wide) / 2 / Math.tan(fov / 2 * D) * mix(1, .8, at(u, 0, .6));
  const pitch = mix(Math.PI / 2, .42, at(u, 0, .7)), yaw = .75 * Math.sin(Math.PI * Math.min(1, u));
  const cx = X((PLAN.x0 + PLAN.x1) / 2), cz = Z((PLAN.y0 + PLAN.y1) / 2), flat = Math.cos(pitch) * r;
  cam.position.set(mix(cx + Math.sin(yaw) * flat, door.x, w), mix(Math.sin(pitch) * r, door.feet + EYE, w), mix(cz + Math.cos(yaw) * flat, door.z, w));
  cam.rotation.set(mix(-pitch, -.06, w), mix(yaw, door.yaw, w), 0);
  cam.fov = mix(fov, wide < 1 ? 82 : 68, w); cam.near = mix(r * .1, .05, w); cam.far = r + 200; cam.updateProjectionMatrix();
  showCeiling(cam.position.y < 4.8); signs.visible = w > .6;
  if (t >= INTRO.end) endIntro();
}
function endIntro() {
  if (mode !== 'intro') return;
  for (const o of Object.values(mesh)) { o.visible = true; o.scale.y = 1; }
  mural.visible = true; mural.scale.y = 1;
  gate.position.y = gateLift; sun.shadow.needsUpdate = true;
  for (const { m, c } of inked) m.color.copy(c);
  scene.background.copy(SKY); street.visible = signs.visible = true;
  street.material.opacity = 1; street.material.transparent = false; street.material.needsUpdate = true;
  scene.remove(paper); cam.near = .05; cam.far = 200;
  tourT = 0; tourFeet = tourPose(0).feet; setMode('tour'); setPlay(true);
}
function startIntro(texture) {
  paper = new THREE.Mesh(new THREE.PlaneGeometry((PLAN.x1 - PLAN.x0) * S, (PLAN.y1 - PLAN.y0) * S),
    new THREE.MeshBasicMaterial({ map: texture, transparent: true, depthWrite: false }));
  paper.rotation.x = -Math.PI / 2; paper.position.set(X((PLAN.x0 + PLAN.x1) / 2), .02, Z((PLAN.y0 + PLAN.y1) / 2));
  scene.add(paper); street.material.transparent = true; street.material.needsUpdate = true;
  size(); mode = 'intro'; document.body.className = 'intro'; $('where').textContent = 'Floor plan';
}
$('skip').onclick = endIntro;

// ---------- modes ----------
let mode = 'tour', shownStop = '';
const orb = { yaw: .75, pitch: .95, r: 38, tx: 6, tz: -10.5 };
const HINT = { walk: matchMedia('(pointer: coarse)').matches ? 'Drag to look. Use the arrows to move, or tap the map.' : '',
  over: 'Drag to turn, scroll or pinch to zoom, right-drag to slide. Some heights are estimates.' };
function setMode(m) {
  mode = m; document.body.className = m;
  document.querySelectorAll('[data-m]').forEach(b => b.setAttribute('aria-pressed', b.dataset.m === m));
  $('tourctl').hidden = m !== 'tour'; $('stops').hidden = m === 'over';
  $('hint').textContent = HINT[m] || ''; walkHint();
  if (m !== 'walk' && document.pointerLockElement) document.exitPointerLock();
  showCeiling(m !== 'over'); signSize(m === 'over' ? .75 : .2, m === 'over' ? 1.6 : 0);
  if (m === 'walk') { me.pitch = 0; canvas.focus({ preventScroll: true }); }
  if (m === 'over') $('where').textContent = 'The whole suite, roof off';
  shownStop = null; size();
}
// Mouse look, as in a first-person game: click the view to capture the mouse, Esc lets it go.
const byMouse = e => e.pointerType ? e.pointerType === 'mouse' : !matchMedia('(pointer: coarse)').matches;   // Safari omits pointerType
const locked = () => document.pointerLockElement === canvas;
function walkHint() {
  if (mode === 'walk' && !HINT.walk) $('hint').textContent = locked()
    ? 'Mouse looks, W A S D moves, left and right arrows turn, Shift runs, G works the gate. Esc frees the mouse.'
    : 'Click the view for mouse look, or drag. W A S D or the arrow keys move, Shift runs.';
  $('hint').hidden = mode === 'tour'; $('stops').hidden = mode === 'over' || locked();
}
function grab() {
  canvas.focus({ preventScroll: true });
  if (locked() || !canvas.requestPointerLock) return;
  try { canvas.requestPointerLock()?.catch?.(() => {}); } catch { /* dragging still works */ }
}
document.addEventListener('pointerlockchange', () => { ptr.clear(); walkHint(); });
document.addEventListener('mousemove', e => {
  if (!locked() || mode !== 'walk') return;
  me.yaw -= e.movementX * .0024; me.pitch = Math.max(-1.3, Math.min(1.3, me.pitch - e.movementY * .0024));
});
$('gate').onclick = () => {
  setGate(!gateShut);
  if (gateShut && mode === 'tour' && tourT < stops.find(s => s.name === 'Main room').t) setPlay(false);   // the tour is about to go through it
};
function setPlay(p) { playing = p; if (p) setGate(false); $('play').textContent = p ? 'Pause' : 'Play'; }
$('play').onclick = () => { if (tourT >= T) { tourT = 0; tourFeet = 0; } setPlay(!playing); };
$('seek').oninput = e => { tourT = e.target.value / 1000 * T; setPlay(false); tourFeet = tourPose(tourT).feet; };
$('seek').onpointerup = () => canvas.focus({ preventScroll: true });   // give the arrow keys back to walking
document.querySelectorAll('[data-m]').forEach(b => b.onclick = e => { setMode(b.dataset.m); if (mode === 'walk' && byMouse(e)) grab(); });
for (const s of stops) {
  const b = document.createElement('button'); b.textContent = s.name; s.b = b; $('stops').append(b);
  b.onclick = () => {
    const p = tourPose(s.t);
    if (mode === 'walk') { Object.assign(me, { x: p.x, z: p.z, feet: p.feet, eye: p.feet + EYE, yaw: p.yaw, pitch: p.pitch }); canvas.focus({ preventScroll: true }); }
    else { tourT = s.t; tourFeet = p.feet; }
  };
}
$('stops').style.justifyContent = 'flex-start';

// ---------- input ----------
const held = new Set(), ptr = new Map(); let pinch = 0;
const MOVE = { KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], KeyD: [1, 0], ArrowLeft: 'l', ArrowRight: 'r' };
addEventListener('keydown', e => {
  if (e.metaKey || e.ctrlKey || e.altKey || (e.target.id === 'seek' && e.code.startsWith('Arrow'))) return;
  if (e.code === 'Space' && mode === 'tour' && e.target.tagName !== 'BUTTON') { e.preventDefault(); $('play').click(); }
  if (e.code === 'KeyG' && !e.repeat) $('gate').click();
  if (mode === 'intro') { if (MOVE[e.code] || e.code === 'Escape') { e.preventDefault(); endIntro(); } return; }
  if (!MOVE[e.code]) return;
  e.preventDefault();
  if (mode !== 'walk') setMode('walk');               // moving takes over from the tour
  held.add(e.code);
});
addEventListener('keyup', e => held.delete(e.code));
addEventListener('blur', () => { held.clear(); fast = false; });
document.querySelectorAll('[data-k]').forEach(b => {
  b.onpointerdown = e => { e.preventDefault(); b.setPointerCapture(e.pointerId); held.add(b.dataset.k); };
  b.onpointerup = b.onpointercancel = b.onlostpointercapture = () => held.delete(b.dataset.k);
  b.oncontextmenu = e => e.preventDefault();
});
canvas.oncontextmenu = e => e.preventDefault();
let slid = 0;
canvas.onclick = e => { if (mode === 'intro') endIntro(); else if (mode === 'walk' && byMouse(e) && slid < 5) grab(); };
canvas.onpointerdown = e => { slid = 0; if (locked()) return; canvas.setPointerCapture(e.pointerId); ptr.set(e.pointerId, { x: e.clientX, y: e.clientY, b: e.button }); pinch = 0; };
canvas.onpointerup = canvas.onpointercancel = e => { ptr.delete(e.pointerId); pinch = 0; };
canvas.onpointermove = e => {
  const p = ptr.get(e.pointerId); if (!p || mode === 'intro') return;
  const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; slid += Math.abs(dx) + Math.abs(dy);
  if (mode === 'over') {
    if (ptr.size === 2) {
      const [a, b] = [...ptr.values()], d = Math.hypot(a.x - b.x, a.y - b.y);
      if (pinch) zoom(pinch / d); pinch = d; return;
    }
    if (p.b === 2) {
      const k = orb.r / innerHeight, c = Math.cos(orb.yaw), s = Math.sin(orb.yaw);
      orb.tx -= (dx * c + dy * s) * k; orb.tz -= (-dx * s + dy * c) * k;
    } else { orb.yaw -= dx * .006; orb.pitch = Math.min(1.55, Math.max(.12, orb.pitch + dy * .005)); }
    return;
  }
  if (mode === 'tour') { if (Math.abs(dx) + Math.abs(dy) < 2) return; setMode('walk'); }
  me.yaw += dx * .0045; me.pitch = Math.max(-1.3, Math.min(1.3, me.pitch + dy * .0045));
};
const zoom = f => orb.r = Math.min(70, Math.max(5, orb.r * f));
canvas.addEventListener('wheel', e => { e.preventDefault(); if (mode === 'over') zoom(Math.exp(e.deltaY * .001)); }, { passive: false });

// ---------- map: one top-down render, cut at 1.2 m ----------
const mini = $('mini'), mk = mini.getContext('2d'), plan = document.createElement('canvas');
const MW = mini.width, MH = mini.height, mscale = Math.min((MW - 8) / (box.max.x - box.min.x), (MH - 8) / (box.max.z - box.min.z));
const mx = x => 4 + (x - box.min.x) * mscale, mz = z => 4 + (z - box.min.z) * mscale;
function drawPlan() {
  plan.width = MW; plan.height = MH;
  const o = new THREE.OrthographicCamera(0, MW / mscale, 0, -MH / mscale, .1, 50);
  o.position.set(box.min.x - 4 / mscale, 20, box.min.z - 4 / mscale); o.rotation.x = -Math.PI / 2;
  const hide = [roof, signs, street, sun], bg = scene.background;
  hide.forEach(h => h.visible = false); scene.background = null;
  const walls = [mesh.perimeter_walls, mesh.interior_walls, mesh.kitchen_wall], old = walls.map(w => w.material);
  walls.forEach(w => w.material = new THREE.MeshBasicMaterial({ color: '#3b3750', side: THREE.DoubleSide }));
  gl.clippingPlanes = [new THREE.Plane(new V3(0, -1, 0), .95)];
  gl.setPixelRatio(1); gl.setSize(MW, MH, false); gl.setClearColor(0, 0); gl.render(scene, o);
  plan.getContext('2d').drawImage(canvas, 0, 0);
  gl.clippingPlanes = []; walls.forEach((w, i) => w.material = old[i]);
  hide.forEach(h => h.visible = true); scene.background = bg;
}
function drawMap(x, z, yaw) {
  mk.clearRect(0, 0, MW, MH); mk.drawImage(plan, 0, 0);
  if (mode === 'over') return;
  mk.save(); mk.translate(mx(x), mz(z)); mk.rotate(-yaw);
  mk.fillStyle = 'rgba(224,17,95,.3)'; mk.beginPath(); mk.moveTo(0, 0); mk.arc(0, 0, 44, -Math.PI / 2 - .55, -Math.PI / 2 + .55); mk.fill();
  mk.fillStyle = '#e0115f'; mk.beginPath(); mk.arc(0, 0, 9, 0, 7); mk.fill(); mk.restore();
}
mini.onclick = e => {
  const r = mini.getBoundingClientRect(), x = ((e.clientX - r.left) / r.width * MW - 4) / mscale + box.min.x, z = ((e.clientY - r.top) / r.height * MH - 4) / mscale + box.min.z;
  const g = groundAt(x, z, 1.2); if (g === null || g < -.1) return;
  for (let a = 0; a < 8; a++) if (blocked(x, z, g, Math.cos(a * Math.PI / 4) * .02, Math.sin(a * Math.PI / 4) * .02)) return;
  Object.assign(me, { x, z, feet: g, eye: g + EYE }); if (mode !== 'walk') setMode('walk');
};

// ---------- loop ----------
function size() {
  const w = innerWidth, h = innerHeight; gl.setPixelRatio(Math.min(devicePixelRatio, 2)); gl.setSize(w, h, false);
  cam.aspect = w / h; cam.fov = mode === 'over' ? 45 : w < h ? 82 : 68; cam.updateProjectionMatrix();
}
addEventListener('resize', size);
let last = performance.now();
function frame(now) {
  const dt = Math.min(.05, (now - last) / 1000); last = now; moveGate(dt);
  if (mode === 'tour') {
    if (playing) { tourT = Math.min(T, tourT + dt); if (tourT >= T) setPlay(false); }
    if (document.activeElement !== $('seek') || playing) $('seek').value = tourT / T * 1000;
    const p = tourPose(tourT);
    tourFeet += (p.feet - tourFeet) * Math.min(1, dt * 7);
    Object.assign(me, { x: p.x, z: p.z, feet: p.feet, eye: tourFeet + EYE, yaw: p.yaw, pitch: p.pitch });
    const s = p.name || 'On the way to ' + (stops.find(q => q.t > tourT) || stops[0]).name.toLowerCase();
    if (s !== shownStop) {
      shownStop = s; $('where').textContent = s;
      for (const q of stops) { q.b.setAttribute('aria-pressed', q.name === s); if (q.name === s) $('stops').scrollTo({ left: q.b.offsetLeft - $('stops').offsetLeft - 60 }); }
    }
  } else if (mode === 'walk') {
    let sx = 0, sz = 0;
    for (const k of held) { const m = MOVE[k]; if (m === 'l') me.yaw += 2.3 * dt; else if (m === 'r') me.yaw -= 2.3 * dt; else { sx += m[0]; sz += m[1]; } }
    const n = Math.hypot(sx, sz);
    const v = n ? (fast ? 5 : 2.6) / n : 0, c = Math.cos(me.yaw), s = Math.sin(me.yaw), k = Math.min(1, dt * 11);
    vel.x += ((sx * c - sz * s) * v - vel.x) * k; vel.z += ((-sx * s - sz * c) * v - vel.z) * k;   // short glide
    if (Math.hypot(vel.x, vel.z) > .03) {
      const ox = me.x, oz = me.z; step(vel.x * dt, vel.z * dt);
      stride += Math.hypot(me.x - ox, me.z - oz);
    }
    me.eye += (me.feet + EYE + (calm ? 0 : Math.sin(stride * 4.2) * .035) - me.eye) * Math.min(1, dt * 12);
    if (shownStop !== 'walk') { shownStop = 'walk'; $('where').textContent = 'Walking freely'; stops.forEach(q => q.b.setAttribute('aria-pressed', false)); }
  }
  if (mode === 'intro') introFrame(dt);
  else if (mode === 'over') {
    const c = Math.cos(orb.pitch), r = orb.r * Math.max(1, 1 / cam.aspect * .8);
    cam.position.set(orb.tx + Math.sin(orb.yaw) * c * r, Math.sin(orb.pitch) * r, orb.tz + Math.cos(orb.yaw) * c * r);
    cam.lookAt(orb.tx, 0, orb.tz);
  } else { cam.position.set(me.x, me.eye, me.z); cam.rotation.set(me.pitch, me.yaw, 0); }
  for (const s of signs.children) s.visible = mode === 'over' || s.position.distanceTo(cam.position) > .95;
  drawMap(me.x, me.z, me.yaw);
  gl.render(scene, cam);
  requestAnimationFrame(frame);
}
let fast = false, stride = 0;
const vel = { x: 0, z: 0 }, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
addEventListener('keydown', e => fast = e.shiftKey); addEventListener('keyup', e => fast = e.shiftKey);
sun.shadow.autoUpdate = false; sun.shadow.needsUpdate = true;
drawPlan(); sun.shadow.needsUpdate = true;
setPlay(playing); setMode('tour');
const begin = () => { last = performance.now(); requestAnimationFrame(frame); };
// Browsers refuse image textures on file:// pages, so opening index.html directly starts at the door.
if (calm || location.protocol === 'file:') begin();
else loadTexture('plan.png').then(startIntro).catch(e => console.warn(e)).then(begin);
/*TEST*/
}
