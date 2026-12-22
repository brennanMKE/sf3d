// Night Compiler: an imaginary 1990s neon club laid over the measured suite. Nothing here is in the real space.
window.DECOR = ({ scene, mesh, solid, cam, canvas, me, lineMat, roof, ceiling, street, X, Z, EYE, calm, setMode, mode }) => {
const $ = id => document.getElementById(id), TAU = Math.PI * 2;
const PINK = '#ff2e93', MINT = '#3df5c4', VIOLET = '#8b5cff', AMBER = '#ffb02e', BLUE = '#2e9bff';
const club = new THREE.Group(); scene.add(club);
const glow = (color, more) => new THREE.MeshBasicMaterial({ color, ...more });
const matte = color => new THREE.MeshLambertMaterial({ color });
function put(geometry, material, x, y, z, parent = club) { const o = new THREE.Mesh(geometry, material); o.position.set(x, y, z); parent.add(o); return o; }
const block = (w, h, d, material, x, y, z, parent) => put(new THREE.BoxGeometry(w, h, d), material, x, y, z, parent);
function drawing(w, h, paint) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const k = c.getContext('2d', { willReadFrequently: !paint }); paint?.(k, w, h);
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; if (!paint) { map.generateMipmaps = false; map.minFilter = THREE.LinearFilter; } return { k, w, h, map };
}

// ---------- house lights down ----------
const undo = [];
const change = (o, key, value) => { const old = o[key]; undo.push(on => { o[key] = on ? value : old; }); };
const tint = (m, color) => { const old = m.color.clone(), now = new THREE.Color(color); undo.push(on => m.color.copy(on ? now : old)); };
scene.traverse(o => {
  if (o.isHemisphereLight) { change(o, 'intensity', .5); const c = o.color.clone(); undo.push(on => o.color.set(on ? '#8d7bff' : c)); }
  if (o.isDirectionalLight) change(o, 'intensity', .1);
});
change(scene, 'background', new THREE.Color('#07050f'));
const fog = new THREE.FogExp2('#120a2a', .03); change(scene, 'fog', fog);
tint(roof.material, '#0d0a1c'); tint(ceiling[0].material, '#2b2347'); tint(street.material, '#3a3650');
tint(lineMat, MINT); change(lineMat, 'opacity', .28);
for (const [name, o] of Object.entries(mesh)) {
  if (name.startsWith('area/')) tint(o.material, '#3a2c78');
  else if (/\/block$/.test(name)) tint(o.material, '#2a2350');       // the blue placeholders
  else if (name === 'floor') tint(o.material, '#77708f');
}

// ---------- lights ----------
const lamps = [[400, 1300, PINK], [625, 1300, MINT], [735, 1390, VIOLET], [520, 1130, BLUE], [400, 1480, AMBER],
  [380, 1040, MINT], [380, 890, PINK], [560, 860, AMBER], [440, 740, VIOLET]].map(([px, py, color], i) => {
  const l = new THREE.PointLight(color, i < 3 ? 9 : 7, 9, 1.5); l.position.set(X(px), 2.2, Z(py)); club.add(l); l.userData = { base: l.intensity, hue: l.color.getHSL({}).h };
  return l;
});

// ---------- neon tubes along the tops of the walls ----------
const tubes = [];
function tube(ax, ay, bx, by, y, color) {
  const a = new THREE.Vector3(X(ax), y, Z(ay)), b = new THREE.Vector3(X(bx), y, Z(by));
  const o = put(new THREE.CylinderGeometry(.018, .018, a.distanceTo(b), 8), glow(color), 0, 0, 0);
  o.position.lerpVectors(a, b, .5); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
  tubes.push(o);
}
for (const y of [2.6, 2.5]) {
  const [p, q] = y > 2.55 ? [PINK, MINT] : [BLUE, VIOLET];
  tube(317, 1226, 317, 1419, y, p); tube(317, 1113, 450, 1113, y, q); tube(317, 1419, 603, 1419, y, q);
  tube(540, 1144.5, 672, 1162, y, p); tube(808, 1336, 808, 1478, y, p); tube(612, 1481, 804, 1481, y, q);
}

// ---------- light-up dance floor ----------
const COLS = 8, ROWS = 9, SIDE = .45, tile = new THREE.Object3D(), shade = new THREE.Color();
const floor = new THREE.InstancedMesh(new THREE.BoxGeometry(SIDE - .03, .016, SIDE - .03), glow('#ffffff'), COLS * ROWS);
for (let i = 0; i < COLS * ROWS; i++) { tile.position.set(X(535) + (i % COLS + .5) * SIDE, .012, Z(1206) + (Math.floor(i / COLS) + .5) * SIDE); tile.updateMatrix(); floor.setMatrixAt(i, tile.matrix); floor.setColorAt(i, shade); }
club.add(floor);

// ---------- rig: trusses, sweeping beams and a mirror ball ----------
const steel = matte('#6b6880');
for (const py of [1225, 1365]) for (const [dy, dz] of [[0, 0], [.16, .08], [0, .16]]) {
  const o = put(new THREE.CylinderGeometry(.016, .016, X(700) - X(530), 6), steel, X(615), 2.44 + dy, Z(py) + dz); o.rotation.z = Math.PI / 2;
}
const cone = new THREE.ConeGeometry(.5, 2.5, 24, 1, true).translate(0, -1.25, 0);
const beams = [PINK, MINT, AMBER, VIOLET, BLUE, PINK].map((color, i) => {
  const head = new THREE.Group(); head.position.set(X(550 + i % 3 * 65), 2.4, Z(i < 3 ? 1228 : 1368)); club.add(head);
  put(new THREE.CylinderGeometry(.07, .09, .18, 14), matte('#1b1928'), 0, .02, 0, head);
  put(cone, glow(color, { transparent: true, opacity: .11, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }), 0, -.05, 0, head);
  return head;
});
const ball = put(new THREE.IcosahedronGeometry(.23, 2).toNonIndexed(), glow('#ffffff', { vertexColors: true }), X(615), 2.2, Z(1295));
{ const n = ball.geometry.attributes.position.count, c = new Float32Array(n * 3);
  for (let i = 0; i < n; i += 3) { shade.setHSL((i * .137) % 1, .55, .35 + (i * .31 % 1) * .5); for (let j = 0; j < 3; j++) shade.toArray(c, (i + j) * 3); }
  ball.geometry.setAttribute('color', new THREE.BufferAttribute(c, 3));
  block(.01, .3, .01, steel, X(615), 2.55, Z(1295)); }

// ---------- signs in neon ----------
function neon(text, w, color, x, y, z, turn, note) {
  const d = drawing(1024, note ? 300 : 220, (k, W, H) => {
    k.textAlign = 'center'; k.textBaseline = 'middle'; k.lineJoin = 'round';
    const write = (t, py, size, c) => {
      k.font = `800 ${size}px Archivo, Helvetica, Arial, sans-serif`;
      size = Math.min(size, size * 900 / k.measureText(t).width); k.font = `800 ${size}px Archivo, Helvetica, Arial, sans-serif`;
      k.shadowColor = c; k.strokeStyle = c;
      for (const [blur, width] of [[46, 9], [22, 9], [8, 7]]) { k.shadowBlur = blur; k.lineWidth = width; k.strokeText(t, W / 2, py); }
      k.shadowBlur = 0; k.strokeStyle = '#fff'; k.lineWidth = 2.5; k.strokeText(t, W / 2, py);
    };
    write(text, 112, 150, color); if (note) write(note, 236, 58, MINT);
  });
  const o = put(new THREE.PlaneGeometry(w, w * d.h / d.w), glow('#ffffff', { map: d.map, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false }), x, y, z);
  o.rotation.y = turn; return o;
}
neon('NIGHT COMPILER', 2.5, PINK, X(440), 2.12, Z(1215), 0, 'open until it builds');
const slant = Math.atan2(-.855, .524);                    // the angled wall by the TV
neon('NO WRONG KEYS', 2.5, AMBER, X(769 - 9), 2.25, Z(1266 + 6), slant);
neon('GAMES', .95, MINT, X(319), 2.28, Z(1317.5), Math.PI / 2);

// ---------- blacklight paintings ----------
function painting(seed) {
  return drawing(512, 384, (k, W, H) => {
    let s = seed; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647, ink = [PINK, MINT, VIOLET, AMBER, BLUE];
    k.fillStyle = '#0c0820'; k.fillRect(0, 0, W, H);
    for (let i = 0; i < 9; i++) {                         // ribbons
      k.strokeStyle = ink[i % 5]; k.lineWidth = 5 + rnd() * 16; k.beginPath(); const y = rnd() * H, a = 30 + rnd() * 70, f = 1 + rnd() * 2, p = rnd() * TAU;
      for (let x = -10; x <= W + 10; x += 8) k.lineTo(x, y + Math.sin(x / W * f * TAU + p) * a); k.stroke();
    }
    for (let i = 0; i < 12; i++) {                        // solder pads and traces
      const x = rnd() * W, y = rnd() * H, d = 20 + rnd() * 60, c = ink[Math.floor(rnd() * 5)]; k.strokeStyle = k.fillStyle = c; k.lineWidth = 4;
      k.beginPath(); k.moveTo(x, y); k.lineTo(x + d, y); k.lineTo(x + d * 1.5, y + d * .5); k.stroke(); k.beginPath(); k.arc(x, y, 9, 0, TAU); k.fill(); k.fillStyle = '#0c0820'; k.beginPath(); k.arc(x, y, 4, 0, TAU); k.fill();
    }
  }).map;
}
[[1261, 1.45, 11], [1378, 1.65, 29]].forEach(([py, w, seed]) => { put(new THREE.PlaneGeometry(w, 1.1), glow('#d8d2f0', { map: painting(seed) }), X(316.5), 1.8, Z(py)).rotation.y = Math.PI / 2; });
put(new THREE.PlaneGeometry(2.4, 1.2), glow('#d8d2f0', { map: painting(53) }), X(542), 1.6, Z(1419.5)).rotation.y = Math.PI;

// ---------- wall of old monitors over the DJ booth ----------
const shows = [0, 1, 2].map(() => drawing(128, 96));
function drawShows(t) {
  { const { k, w, h } = shows[0]; for (let y = 0; y < h; y += 8) for (let x = 0; x < w; x += 8) { k.fillStyle = `hsl(${(Math.sin(x / 21 + t) + Math.sin(y / 17 - t * .8) + Math.sin((x + y) / 26 + t * .6)) * 60 + 265} 90% 55%)`; k.fillRect(x, y, 8, 8); } }
  { const { k, w, h } = shows[1]; k.fillStyle = '#04140f'; k.fillRect(0, 0, w, h); const row = Math.floor(t * 3);
    for (let r = 0; r < 12; r++) for (let c = 0; c < 15; c++) { const v = Math.abs(Math.sin((r + row) * 12.9 + c * 78.2) * 43758.5) % 1; if (v > .45) { k.fillStyle = v > .93 ? PINK : MINT; k.fillRect(4 + c * 8, 2 + r * 8, v > .7 ? 6 : 3, 5); } } }
  { const { k, w, h } = shows[2]; k.fillStyle = '#0a0620'; k.fillRect(0, 0, w, h); k.lineWidth = 2.5;
    [PINK, AMBER, BLUE].forEach((c, i) => { k.strokeStyle = c; k.beginPath(); for (let x = 0; x <= w; x += 3) k.lineTo(x, h / 2 + Math.sin(x / (9 + i * 5) + t * (2 + i)) * Math.sin(x / w * Math.PI) * (34 - i * 7)); k.stroke(); }); }
  shows.forEach(s => { s.map.needsUpdate = true; });
}
drawShows(0);
const screens = shows.map(s => glow('#ffffff', { map: s.map })), shellMat = matte('#4a475c'), dark = matte('#1d1a2b');
const wall = new THREE.Group(); wall.position.set(X(604), 0, Z(1153)); wall.rotation.y = Math.atan2(-.129, .992); club.add(wall);
for (let i = 0; i < 10; i++) {
  const x = (i % 5 - 2) * .57, y = i < 5 ? 1.68 : 2.13;
  block(.53, .42, .2, shellMat, x, y, .22, wall); put(new THREE.PlaneGeometry(.43, .32), screens[(i * 2 + (i > 4)) % 3], x, y, .325, wall);
}
const booth = new THREE.Group(); booth.position.set(X(589), .92, Z(1170)); booth.rotation.y = wall.rotation.y; club.add(booth);
const platters = [-.62, .62].map(x => {
  block(.46, .09, .38, dark, x, .045, 0, booth); const p = put(new THREE.CylinderGeometry(.155, .155, .02, 28), matte('#0b0a12'), x - .04, .1, 0, booth);
  put(new THREE.CylinderGeometry(.05, .05, .022, 20), glow(x < 0 ? PINK : MINT), 0, .002, 0, p); block(.02, .004, .09, glow('#ffffff'), 0, .013, .1, p); block(.015, .015, .26, steel, x + .17, .115, .02, booth); return p;
});
block(.42, .1, .38, dark, 0, .05, 0, booth);
for (let i = 0; i < 12; i++) block(.035, .02, .035, glow([PINK, MINT, AMBER][i % 3]), (i % 4 - 1.5) * .08, .105, (Math.floor(i / 4) - 1) * .09, booth);
// a speaker stack beside the booth
const drums = [];
for (const [px, py, turn] of [[700, 1190, -.5]]) {
  const s = new THREE.Group(); s.position.set(X(px), 0, Z(py)); s.rotation.y = turn; club.add(s);
  solid.push(block(.56, 1.5, .46, dark, 0, .75, 0, s));
  for (const [y, r] of [[.38, .2], [.88, .2], [1.27, .1]]) { drums.push(put(new THREE.CylinderGeometry(r, r * .6, .05, 28).rotateX(Math.PI / 2), matte('#5b5570'), 0, y, .24, s)); put(new THREE.TorusGeometry(r + .015, .009, 8, 36), glow(MINT), 0, y, .245, s); }
}
// loose cables overhead
const rubber = matte('#15131f');
for (const [a, b, sag] of [[[330, 1230], [520, 1300], .35], [[340, 1410], [560, 1365], .3], [[700, 1225], [800, 1345], .3], [[470, 1240], [560, 1160], .25]]) {
  const p = a.map((v, i) => (v + b[i]) / 2), curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(X(a[0]), 2.68, Z(a[1])), new THREE.Vector3(X(p[0]), 2.68 - sag * 2, Z(p[1])), new THREE.Vector3(X(b[0]), 2.68, Z(b[1])));
  club.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 20, .014, 6), rubber));
}

// ---------- Glow Moth: light every lamp, keep away from the static ----------
const game = drawing(256, 224), G = { w: 256, h: 224 };
const push = new Set(); let aim = null, play = false;
function deal(level, keep) {
  let s = level * 7919 + 17; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  const lit = [], moths = { x: 128, y: 190, vx: 0, vy: 0 };
  while (lit.length < 5 + Math.min(level, 5)) { const p = { x: 24 + rnd() * 208, y: 40 + rnd() * 130, on: 0 }; if (lit.every(q => Math.hypot(p.x - q.x, p.y - q.y) > 34)) lit.push(p); }
  const hiss = Array.from({ length: 1 + Math.min(level, 6) }, (_, i) => { const a = rnd() * TAU, v = 32 + level * 5; return { x: 30 + rnd() * 196, y: 40 + i * 14, vx: Math.cos(a) * v, vy: Math.sin(a) * v }; });
  return { level, lamps: lit, moth: moths, hiss, score: 0, lives: 3, safe: 2, over: false, ...keep };
}
let g = deal(1), best = 0;
function moveGame(dt, t) {
  const m = g.moth; let ax = 0, ay = 0;
  if (g.over) return;
  if (!play) {                                            // demo: drift to the nearest dark lamp
    const p = g.lamps.filter(l => !l.on).sort((a, b) => Math.hypot(a.x - m.x, a.y - m.y) - Math.hypot(b.x - m.x, b.y - m.y))[0]; if (p) { ax = p.x - m.x; ay = p.y - m.y; }
  } else if (aim) { ax = aim.x - m.x; ay = aim.y - m.y; if (Math.hypot(ax, ay) < 4) ax = ay = 0; }
  else { ax = push.has('r') - push.has('l'); ay = push.has('d') - push.has('u'); }
  const n = Math.hypot(ax, ay) || 1, pull = play ? 420 : 130, drag = Math.exp(-3.2 * dt);
  m.vx = (m.vx + ax / n * pull * dt) * drag; m.vy = (m.vy + ay / n * pull * dt) * drag;
  m.x = Math.min(248, Math.max(8, m.x + m.vx * dt)); m.y = Math.min(214, Math.max(28, m.y + m.vy * dt));
  for (const l of g.lamps) if (!l.on && Math.hypot(l.x - m.x, l.y - m.y) < 12) { l.on = t; g.score += 10 * g.level; }
  g.safe -= dt;
  for (const h of g.hiss) {
    h.x += h.vx * dt; h.y += h.vy * dt;
    if (h.x < 8 || h.x > 248) { h.vx = Math.abs(h.vx) * (h.x < 8 ? 1 : -1); } if (h.y < 28 || h.y > 214) { h.vy = Math.abs(h.vy) * (h.y < 28 ? 1 : -1); }
    if (play && g.safe < 0 && Math.hypot(h.x - m.x, h.y - m.y) < 12) { g.lives--; g.safe = 2; if (!g.lives) { g.over = true; best = Math.max(best, g.score); } }
  }
  if (g.lamps.every(l => l.on)) g = deal(play ? g.level + 1 : 1, play ? { score: g.score + 50, lives: g.lives } : {});
}
function drawGame(t) {
  const { k } = game, m = g.moth; k.fillStyle = '#0a0720'; k.fillRect(0, 0, G.w, G.h);
  k.fillStyle = '#1b1442'; for (let i = 0; i < 40; i++) k.fillRect(i * 67 % 256, 24 + i * 43 % 200, 2, 2);
  for (const l of g.lamps) {
    if (l.on) { const r = k.createRadialGradient(l.x, l.y, 1, l.x, l.y, 24); r.addColorStop(0, 'rgba(255,190,70,.75)'); r.addColorStop(1, 'rgba(255,190,70,0)'); k.fillStyle = r; k.fillRect(l.x - 24, l.y - 24, 48, 48); }
    k.fillStyle = l.on ? '#fff0c0' : '#5a4f94'; k.beginPath(); k.arc(l.x, l.y, 6, 0, TAU); k.fill(); k.fillRect(l.x - 3, l.y + 6, 6, 4);
  }
  g.hiss.forEach((h, i) => { k.strokeStyle = PINK; k.lineWidth = 2; k.beginPath(); for (let a = 0; a <= 10; a++) { const r = a % 2 ? 4 : 10; k.lineTo(h.x + Math.cos(a / 10 * TAU + t * 2 + i) * r, h.y + Math.sin(a / 10 * TAU + t * 2 + i) * r); } k.stroke(); });
  k.globalAlpha = play && g.safe > 0 ? .55 : 1; const flap = 5 + Math.sin(t * 14) * 2.5; k.fillStyle = MINT;
  for (const s of [-1, 1]) { k.beginPath(); k.ellipse(m.x + s * flap, m.y - 2, flap, 6, s * .5, 0, TAU); k.fill(); } k.fillStyle = '#fff'; k.fillRect(m.x - 1.5, m.y - 6, 3, 12); k.globalAlpha = 1;
  k.font = '700 12px ui-monospace, Menlo, monospace'; k.textBaseline = 'top'; k.fillStyle = '#fff'; k.textAlign = 'left'; k.fillText('SCORE ' + g.score, 8, 7);
  k.textAlign = 'right'; k.fillText(play ? 'LIVES ' + g.lives : 'BEST ' + best, 248, 7);
  const say = (a, b) => { k.fillStyle = 'rgba(10,7,32,.82)'; k.fillRect(18, 78, 220, 66); k.textAlign = 'center'; k.fillStyle = AMBER; k.font = '800 26px ui-monospace, Menlo, monospace'; k.fillText(a, 128, 86); k.fillStyle = '#fff'; k.font = '700 11px ui-monospace, Menlo, monospace'; k.fillText(b, 128, 122); };
  if (!play) say('GLOW MOTH', 'LIGHT LAMPS, DODGE STATIC'); else if (g.over) say('LIGHTS OUT', 'SPACE OR TAP TO TRY AGAIN');
  game.map.needsUpdate = true;
}

// ---------- arcade cabinets ----------
function cabinet(px, py, turn, trim, title, screen) {
  const c = new THREE.Group(); c.position.set(X(px), 0, Z(py)); c.rotation.y = turn; club.add(c);
  const side = new THREE.Shape(); [[-.4, 0], [.3, 0], [.3, .82], [.42, .95], [.4, 1.0], [.17, 1.08], [.03, 1.58], [.24, 1.66], [.24, 1.86], [-.4, 1.86]].forEach(([z, y], i) => side[i ? 'lineTo' : 'moveTo'](z, y));
  const body = new THREE.ExtrudeGeometry(side, { depth: .6, bevelEnabled: false }).rotateY(-Math.PI / 2).translate(.3, 0, 0);
  solid.push(put(body, dark, 0, 0, 0, c));
  c.add(new THREE.LineSegments(new THREE.EdgesGeometry(body, 25), new THREE.LineBasicMaterial({ color: trim })));
  const tilt = -Math.atan2(.14, .5), face = put(new THREE.PlaneGeometry(.52, .455), glow('#ffffff', { map: screen, fog: false }), 0, 1.33, .107, c); face.rotation.x = tilt;
  const top = drawing(512, 128, (k, W, H) => { k.fillStyle = trim; k.fillRect(0, 0, W, H); k.fillStyle = '#0c0820'; k.font = '800 76px Archivo, Helvetica, Arial, sans-serif'; k.textAlign = 'center'; k.textBaseline = 'middle'; k.fillText(title, W / 2, H / 2 + 5, W - 40); });
  put(new THREE.PlaneGeometry(.56, .16), glow('#ffffff', { map: top.map }), 0, 1.76, .245, c);
  put(new THREE.CylinderGeometry(.009, .009, .09), steel, -.14, 1.07, .29, c); put(new THREE.SphereGeometry(.026, 14, 10), glow(PINK), -.14, 1.12, .29, c);
  [MINT, AMBER, BLUE].forEach((color, i) => put(new THREE.CylinderGeometry(.021, .021, .02, 14), glow(color), .04 + i * .075, 1.05, .29, c));
  block(.2, .24, .01, matte('#4a475c'), 0, .45, .303, c); [-.04, .04].forEach(x => block(.012, .05, .01, glow(AMBER), x, .49, .31, c));
  return face;
}
const face = cabinet(332, 1317.5, Math.PI / 2, MINT, 'GLOW MOTH', game.map);
cabinet(793, 1352, -Math.PI / 2, PINK, 'SOLDER RUN', shows[2].map); cabinet(793, 1384, -Math.PI / 2, AMBER, 'BIT GARDEN', shows[0].map);

// ---------- playing ----------
const spot = new THREE.Vector3(), out = new THREE.Vector3(), KEYS = { ArrowUp: 'u', KeyW: 'u', ArrowDown: 'd', KeyS: 'd', ArrowLeft: 'l', KeyA: 'l', ArrowRight: 'r', KeyD: 'r' };
function enter() {
  setLights(true); setMode('walk'); Object.assign(me, { x: X(332) + 1.15, z: Z(1317.5), feet: 0, eye: EYE, yaw: Math.PI / 2, pitch: -.15 });
  document.exitPointerLock?.(); play = true; aim = null; push.clear(); g = deal(1); document.documentElement.classList.add('arcade'); $('leave').focus({ preventScroll: true });
}
function leave() { play = false; g = deal(1); document.documentElement.classList.remove('arcade'); canvas.focus({ preventScroll: true }); }
$('arcade').onclick = enter; $('leave').onclick = leave;
addEventListener('keydown', e => {
  if (!play || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.code === 'Escape') leave();
  else if (KEYS[e.code]) { aim = null; push.add(KEYS[e.code]); }
  else if (e.code === 'Space') { if (g.over) g = deal(1); }
  else return;
  e.preventDefault(); e.stopImmediatePropagation();
}, true);
addEventListener('keyup', e => { push.delete(KEYS[e.code]); }, true);
addEventListener('blur', () => push.clear());
const ray = new THREE.Raycaster();
function point(e) {
  if (!play) return; e.stopImmediatePropagation(); e.preventDefault();
  if (e.type === 'pointerdown' && g.over) { g = deal(1); return; }
  if (e.type === 'pointermove' && !e.buttons) return;
  ray.setFromCamera(new THREE.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2), cam);
  const h = ray.intersectObject(face)[0]; if (h) aim = { x: h.uv.x * G.w, y: (1 - h.uv.y) * G.h };
}
for (const type of ['pointerdown', 'pointermove', 'click']) addEventListener(type, e => { if (e.target === canvas) point(e); }, true);
addEventListener('pointerup', () => { aim = null; }, true);

// ---------- the switch ----------
let down = false;
function setLights(on) { if (on === down) return; down = on; undo.forEach(f => f(on)); club.visible = on; $('house').textContent = on ? 'House lights on' : 'House lights off'; }
$('house').onclick = () => setLights(!down);
setLights(true);

let clock = 0, tick = 1;
return { state: () => ({ play, x: g.moth.x, y: g.moth.y, score: g.score, lives: g.lives, over: g.over }), frame(dt) {
  if (!down) return;
  clock += dt; tick += dt; const t = calm ? 0 : clock, over = mode() === 'over';
  fog.density = over ? 0 : .03; cam.updateMatrixWorld();
  // slow fades only, nothing that flashes
  lamps.forEach((l, i) => { l.intensity = l.userData.base * (.8 + .2 * Math.sin(t * .9 + i * 1.7)); l.color.setHSL((l.userData.hue + .07 * Math.sin(t * .25 + i)) % 1, 1, .58); });
  beams.forEach((b, i) => { b.rotation.set(Math.sin(t * .6 + i * 1.3) * .5, 0, Math.cos(t * .47 + i * 2.1) * .6); });
  ball.rotation.y = t * .4; platters.forEach((p, i) => { p.rotation.y = -t * (3.2 + i * .3); });
  drums.forEach((d, i) => { d.scale.z = 1 + .35 * Math.abs(Math.sin(t * 3 + (i % 3) * .4)); });
  for (let i = 0; i < COLS * ROWS; i++) { const x = i % COLS, y = Math.floor(i / COLS); shade.setHSL((.78 + .22 * Math.sin(x * .55 + t * .7) * Math.cos(y * .5 - t * .5)) % 1, .95, .3 + .16 * Math.sin((x + y) * .8 - t * 1.4)); floor.setColorAt(i, shade); }
  floor.instanceColor.needsUpdate = true;
  moveGame(calm && !play ? 0 : dt, clock);
  if (play || tick > .08) drawGame(play || !calm ? clock : 0);
  if (tick > .08) { drawShows(t); tick = 0; }
  if (play) {                                             // stand at the screen
    face.updateWorldMatrix(true, false); face.getWorldPosition(spot); out.set(0, 0, 1).transformDirection(face.matrixWorld);
    cam.position.copy(spot).addScaledVector(out, Math.max(.46, .5 / cam.aspect)); cam.lookAt(spot);
  }
} };
};
