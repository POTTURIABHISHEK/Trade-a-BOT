/*
lookScenes.ts

WHAT IT DOES : Draws the moving scenery behind the screens for each of the six looks (Ridge Horizon, Neon City, Warp
               Tunnel, World Orbit, Crystal Light, Retro Grid), on a plain 2D canvas.
WHY NEEDED   : The owner approved these six looks in docs/design/ui_preview.html; this is the same drawing, built
               into the real dashboard (2 Dec 2026).
CHANGE IT    : when you want a look's scenery to change. Scenery only: none of it shows market data.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Same pictures as the approved preview.
*/
import type { LookName } from "../services/looks";

type Ctx = CanvasRenderingContext2D;
type Pt = number[];
export type Scene = (g: Ctx, w: number, h: number, t: number, mx: number, my: number) => void;

const TAU = Math.PI * 2;
/** the same number every time for the same input, so the scenery does not flicker */
const rnd = (n: number) => {
  const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return v - Math.floor(v);
};
const wash = (g: Ctx, w: number, h: number, stops: [number, string][]) => {
  const q = g.createLinearGradient(0, 0, 0, h);
  stops.forEach(([at, colour]) => q.addColorStop(at, colour));
  g.fillStyle = q;
  g.fillRect(0, 0, w, h);
};
const halo = (g: Ctx, x: number, y: number, r: number, rgb: string, a: number) => {
  if (!(r > 0)) return;
  const q = g.createRadialGradient(x, y, 0, x, y, r);
  q.addColorStop(0, `rgba(${rgb},${a})`);
  q.addColorStop(1, `rgba(${rgb},0)`);
  g.fillStyle = q;
  g.fillRect(x - r, y - r, r * 2, r * 2);
};
const shape = (g: Ctx, pts: Pt[], fill: string | null, line?: string, width = 1) => {
  g.beginPath();
  pts.forEach((p, i) => (i ? g.lineTo(p[0]!, p[1]!) : g.moveTo(p[0]!, p[1]!)));
  g.closePath();
  if (fill) {
    g.fillStyle = fill;
    g.fill();
  }
  if (line) {
    g.strokeStyle = line;
    g.lineWidth = width;
    g.stroke();
  }
};
const stars = (g: Ctx, w: number, h: number, t: number, n: number, rgb: string, top: number) => {
  for (let i = 0; i < n; i++) {
    const a = 0.25 + 0.6 * Math.abs(Math.sin(t * 0.7 + i));
    g.fillStyle = `rgba(${rgb},${a * rnd(i + 3)})`;
    const s = 1 + rnd(i + 9) * 1.4;
    g.fillRect((rnd(i) * w + t * (2 + rnd(i + 5) * 6)) % w, rnd(i + 1) * h * top, s, s);
  }
};

/* 1. flying over mountain ridges toward a low sun */
const horizon: Scene = (g, w, h, t, mx, my) => {
  const hz = h * 0.47 + my * h * 0.05;
  wash(g, w, h, [[0, "#06080b"], [0.36, "#0b1017"], [0.47, "#2a1e14"], [0.58, "#050608"], [1, "#050608"]]);
  stars(g, w, h, t, 70, "230,225,215", 0.36);
  g.save();
  g.translate(w * (0.68 - mx * 0.05), hz);
  g.scale(1, 0.34);
  halo(g, 0, 0, w * 0.46, "244,178,96", 0.66);
  g.restore();
  const rows = 34, travel = t * 1.5, part = travel % 1, unit = h / 900;
  for (let r = rows; r >= 1; r--) {
    const near = 1 - (r - part) / rows, z = Math.floor(travel) + r;
    const base = hz + Math.pow(near, 2.1) * h * 0.62 + 4 * unit, tall = h * 0.025 + Math.pow(near, 1.6) * h * 0.17;
    g.beginPath();
    for (let i = 0; i <= 130; i++) {
      const u = i / 130, x = u * w, su = u * 5.2 + mx * (0.3 + near);
      const q = Math.sin(su * 1.7 + z * 0.378) * 0.5 + Math.sin(su * 3.9 - z * 0.714) * 0.25 +
        Math.sin(su * 8.3 + z * 1.3) * 0.11 + Math.sin(su * 17 + z * 2.1) * 0.045;
      const valley = 0.18 + Math.min(1, Math.abs(u - 0.62 + mx * 0.1) * 2.3);
      const y = base - Math.pow(Math.max(0, q + 0.55), 1.5) * tall * valley;
      if (i) g.lineTo(x, y);
      else g.moveTo(x, y);
    }
    g.lineTo(w, h + 20);
    g.lineTo(0, h + 20);
    g.closePath();
    g.fillStyle = `rgba(${Math.round(24 - 14 * near)},${Math.round(23 - 13 * near)},${Math.round(25 - 13 * near)},.97)`;
    g.fill();
    const a = Math.min(1, (1 - near) * 1.6 + 0.15) * 0.55 + 0.25, fade = Math.min(1, (rows - r + part) / 5);
    const e = g.createLinearGradient(0, 0, w, 0);
    e.addColorStop(0, `rgba(112,132,160,${a * 0.55 * fade})`);
    e.addColorStop(0.66, `rgba(232,176,104,${Math.min(1, a * 1.3) * fade})`);
    e.addColorStop(1, `rgba(112,120,140,${a * 0.5 * fade})`);
    g.strokeStyle = e;
    g.lineWidth = (0.8 + near) * Math.max(0.6, unit);
    g.stroke();
  }
};

/* 2. driving between 3D towers */
const city: Scene = (g, w, h, t, mx, my) => {
  const hz = h * (0.44 + my * 0.06), f = h * 0.9, eye = 2.3, cx = mx * 2.4, far = 26;
  const P = (x: number, y: number, z: number): Pt => [w * 0.5 + ((x - cx) * f) / z, hz + ((eye - y) * f) / z];
  wash(g, w, h, [[0, "#02040c"], [0.3, "#07142a"], [0.45, "#0d3a52"], [0.46, "#041019"], [1, "#02060b"]]);
  stars(g, w, h, t * 0.4, 60, "170,220,255", 0.3);
  halo(g, w * 0.5, hz, w * 0.38, "40,210,230", 0.34);
  const travel = t * 2.6, part = travel % 1;
  const lanes = [-7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7].sort((a, b) => Math.abs(b) - Math.abs(a));
  for (let r = far; r >= 1; r--) {
    const z = r - part + 0.35, id = Math.floor(travel) + r, fade = Math.min(1, (far - z) / 9);
    if (z < 0.6) continue;
    for (const lane of lanes) {
      const n = id * 31 + lane * 7, tall = 0.5 + Math.pow(rnd(n), 2.2) * (2.2 + Math.abs(lane) * 0.75);
      const x0 = lane * 1.15 - 0.42, x1 = x0 + 0.84, back = z + 0.7;
      const col = rnd(n + 2) > 0.84 ? "255,80,190" : "60,225,235";
      const side = lane < 0 ? x1 : x0;
      shape(g, [P(side, 0, z), P(side, tall, z), P(side, tall, back), P(side, 0, back)], `rgba(6,22,36,${0.96 * fade})`, `rgba(${col},${0.22 * fade})`);
      shape(g, [P(x0, 0, z), P(x0, tall, z), P(x1, tall, z), P(x1, 0, z)], `rgba(5,15,28,${0.97 * fade})`, `rgba(${col},${(0.28 + 0.45 / (1 + z * 0.12)) * fade})`);
      if (z < 11)
        for (let k = 0; k < Math.min(14, tall * 5); k++) {
          if (rnd(n + k * 13) < 0.62) continue;
          const wx = x0 + 0.12 + (k % 3) * 0.23, wy = 0.15 + Math.floor(k / 3) * 0.34;
          if (wy > tall - 0.2) continue;
          const a = P(wx, wy, z), b = P(wx + 0.13, wy + 0.13, z);
          g.fillStyle = `rgba(${rnd(n + k) > 0.5 ? "255,214,140" : col},${0.75 * fade * (1 - z / 12) + 0.12})`;
          g.fillRect(a[0]!, b[1]!, b[0]! - a[0]!, a[1]! - b[1]!);
        }
    }
    g.strokeStyle = `rgba(60,225,235,${0.35 * fade})`;
    g.lineWidth = 1;
    g.beginPath();
    const l = P(-1.5, 0, z), rr = P(1.5, 0, z);
    g.moveTo(l[0]!, l[1]!);
    g.lineTo(rr[0]!, rr[1]!);
    g.stroke();
    shape(g, [P(-0.04, 0, z), P(0.04, 0, z), P(0.04, 0, z + 0.45), P(-0.04, 0, z + 0.45)], `rgba(255,214,140,${0.8 * fade})`);
  }
  for (const x of [-1.5, 1.5]) {
    g.strokeStyle = "rgba(255,80,190,.75)";
    g.lineWidth = 2;
    g.beginPath();
    const a = P(x, 0, 0.7), b = P(x, 0, far);
    g.moveTo(a[0]!, a[1]!);
    g.lineTo(b[0]!, b[1]!);
    g.stroke();
  }
};

/* 3. flying through a turning hexagon tunnel */
const tunnel: Scene = (g, w, h, t, mx, my) => {
  g.fillStyle = "#07030f";
  g.fillRect(0, 0, w, h);
  const cx = w * (0.6 - mx * 0.12), cy = h * (0.5 - my * 0.12), R = Math.max(w, h) * 0.5, rings = 30;
  const travel = t * 2.4, part = travel % 1;
  halo(g, cx, cy, Math.max(w, h) * 0.35, "190,90,255", 0.55);
  const ring = (k: number) => {
    const z = (k - part) * 0.42 + 0.75, id = Math.floor(travel) + k, turn = id * 0.11 + t * 0.12, bend = Math.min(1, z / (rings * 0.42));
    return {
      id,
      p: Array.from({ length: 6 }, (_, i): Pt => {
        const a = (i / 6) * TAU + turn;
        return [cx + (Math.cos(a) * R * 1.05) / z + Math.sin(t * 0.5 + id * 0.2) * bend * w * 0.06,
          cy + (Math.sin(a) * R * 1.05) / z + Math.cos(t * 0.4 + id * 0.17) * bend * h * 0.07];
      }),
    };
  };
  let behind = ring(rings);
  for (let k = rings - 1; k >= 0; k--) {
    const front = ring(k), fade = Math.max(0, 1 - k / rings);
    for (let i = 0; i < 6; i++) {
      const j = (i + 1) % 6, odd = (i + front.id) % 2, violet = front.id % 5 === 0;
      shape(g, [front.p[i]!, front.p[j]!, behind.p[j]!, behind.p[i]!],
        odd ? `rgba(46,14,86,${0.2 + 0.55 * fade})` : `rgba(17,6,38,${0.5 + 0.4 * fade})`,
        `rgba(${violet ? "90,230,255" : "196,110,255"},${0.12 + 0.6 * fade})`, violet ? 2.2 : 1);
    }
    behind = front;
  }
  for (let i = 0; i < 90; i++) {
    const a = rnd(i) * TAU, u = (rnd(i + 1) + t * (0.25 + rnd(i + 2) * 0.5)) % 1, d = Math.pow(u, 3) * Math.max(w, h) * 0.8, len = d * 0.12;
    g.strokeStyle = `rgba(225,200,255,${u * 0.8})`;
    g.lineWidth = u * 2;
    g.beginPath();
    g.moveTo(cx + Math.cos(a) * d, cy + Math.sin(a) * d);
    g.lineTo(cx + Math.cos(a) * (d + len), cy + Math.sin(a) * (d + len));
    g.stroke();
  }
};

/* 4. a turning dotted globe with orbit rings and travelling light */
const globe: Scene = (g, w, h, t, mx, my) => {
  wash(g, w, h, [[0, "#020814"], [0.6, "#05142b"], [1, "#020712"]]);
  stars(g, w, h, t * 0.5, 130, "190,220,255", 1);
  const cx = w * (0.57 - mx * 0.05), cy = h * (0.52 - my * 0.05), R = Math.min(w, h) * 0.29, spin = t * 0.22 + mx * 1.2, tilt = 0.42 + my * 0.6;
  const turn = (x: number, y: number, z: number) => {
    const X = x * Math.cos(spin) + z * Math.sin(spin), Z = z * Math.cos(spin) - x * Math.sin(spin);
    const Y = y * Math.cos(tilt) - Z * Math.sin(tilt), Z2 = y * Math.sin(tilt) + Z * Math.cos(tilt), k = 3.2 / (3.2 - Z2);
    return { x: cx + X * R * k, y: cy + Y * R * k, z: Z2, k };
  };
  halo(g, cx, cy, R * 1.9, "40,130,255", 0.34);
  const orbit = (r: number, lean: number, speed: number, rgb: string) => {
    const point = (a: number) => {
      const x = Math.cos(a) * r, y = Math.sin(a) * r * Math.sin(lean), z = Math.sin(a) * r * Math.cos(lean);
      const Y = y * Math.cos(tilt) - z * Math.sin(tilt), Z = y * Math.sin(tilt) + z * Math.cos(tilt), k = 3.2 / (3.2 - Z);
      return { x: cx + x * R * k, y: cy + Y * R * k, z: Z, k };
    };
    for (let i = 0; i < 120; i++) {
      const a = point((i / 120) * TAU), b = point(((i + 1) / 120) * TAU);
      g.strokeStyle = `rgba(${rgb},${a.z > 0 ? 0.55 : 0.14})`;
      g.lineWidth = a.z > 0 ? 1.4 : 1;
      g.beginPath();
      g.moveTo(a.x, a.y);
      g.lineTo(b.x, b.y);
      g.stroke();
    }
    const s = point(t * speed);
    halo(g, s.x, s.y, 16 * s.k, rgb, 0.9);
    g.fillStyle = "#fff";
    g.beginPath();
    g.arc(s.x, s.y, 2.4 * s.k, 0, TAU);
    g.fill();
  };
  const ball = g.createRadialGradient(cx - R * 0.4, cy - R * 0.45, R * 0.1, cx, cy, R);
  ball.addColorStop(0, "#123e78");
  ball.addColorStop(0.6, "#07204a");
  ball.addColorStop(1, "#031029");
  g.fillStyle = ball;
  g.beginPath();
  g.arc(cx, cy, R * 0.99, 0, TAU);
  g.fill();
  halo(g, cx, cy, R * 1.16, "80,180,255", 0.2);
  g.strokeStyle = "rgba(130,215,255,.85)";
  g.lineWidth = 1.6;
  g.beginPath();
  g.arc(cx, cy, R * 1.005, 0, TAU);
  g.stroke();
  const wire = (at: (u: number) => [number, number, number]) => {
    let prev: { x: number; y: number } | null = null;
    for (let i = 0; i <= 72; i++) {
      const p = turn(...at((i / 72) * TAU));
      if (prev && p.z > 0) {
        g.strokeStyle = `rgba(110,190,255,${0.16 + 0.32 * p.z})`;
        g.lineWidth = 1;
        g.beginPath();
        g.moveTo(prev.x, prev.y);
        g.lineTo(p.x, p.y);
        g.stroke();
      }
      prev = p;
    }
  };
  for (let m = 0; m < 9; m++) {
    const a = (m / 9) * Math.PI;
    wire((u) => [Math.cos(u) * Math.cos(a), Math.sin(u), Math.cos(u) * Math.sin(a)]);
  }
  for (const y of [-0.7, -0.38, 0, 0.38, 0.7])
    wire((u) => [Math.cos(u) * Math.sqrt(1 - y * y), y, Math.sin(u) * Math.sqrt(1 - y * y)]);
  for (let i = 0; i < 1800; i++) {
    const y = 1 - (i + 0.5) / 900, r = Math.sqrt(Math.max(0, 1 - y * y)), a = i * 2.39996, p = turn(Math.cos(a) * r, y, Math.sin(a) * r);
    const land = Math.sin(a * 0.9 + y * 5) + Math.sin(y * 9 + Math.cos(a * 2.3) * 2) > 0.35;
    const alpha = p.z > 0 ? 0.45 + 0.55 * p.z : 0.1;
    g.fillStyle = land ? `rgba(110,230,255,${alpha})` : `rgba(90,140,220,${alpha * 0.45})`;
    const s = (land ? 3 : 1.8) * p.k * Math.max(0.55, R / 300);
    g.fillRect(p.x, p.y, s, s);
  }
  const place = (i: number): [number, number, number] => {
    const y = rnd(i * 3) * 1.4 - 0.7, r = Math.sqrt(1 - y * y), a = rnd(i * 3 + 1) * TAU;
    return [Math.cos(a) * r, y, Math.sin(a) * r];
  };
  for (let n = 0; n < 7; n++) {
    const A = place(n), B = place(n + 11), head = (t * 0.28 + n / 7) % 1.35;
    let prev: { x: number; y: number } | null = null;
    for (let i = 0; i <= 40; i++) {
      const u = i / 40, m = A.map((v, j) => v * (1 - u) + B[j]! * u), len = Math.hypot(...m) || 1;
      const lift = (1 + Math.sin(u * Math.PI) * 0.28) / len, p = turn(m[0]! * lift, m[1]! * lift, m[2]! * lift);
      if (prev && p.z > -0.15) {
        const lit = Math.max(0, 1 - Math.abs(u - head) * 5);
        g.strokeStyle = `rgba(255,196,110,${0.14 + lit * 0.86})`;
        g.lineWidth = 1 + lit * 2;
        g.beginPath();
        g.moveTo(prev.x, prev.y);
        g.lineTo(p.x, p.y);
        g.stroke();
      }
      prev = p;
    }
  }
  orbit(1.34, 0.35, 0.5, "110,200,255");
  orbit(1.55, -0.62, -0.34, "255,196,110");
  orbit(1.78, 1.1, 0.22, "150,160,255");
};

/* 5. glass crystals floating in daylight */
const OCT = { v: [[1, 0, 0], [-1, 0, 0], [0, 1.5, 0], [0, -1.5, 0], [0, 0, 1], [0, 0, -1]],
  f: [[0, 2, 4], [4, 2, 1], [1, 2, 5], [5, 2, 0], [4, 3, 0], [1, 3, 4], [5, 3, 1], [0, 3, 5]] };
const CUBE = { v: [[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]].map((p) => p.map((v) => v * 0.78)),
  f: [[0, 1, 2, 3], [5, 4, 7, 6], [4, 0, 3, 7], [1, 5, 6, 2], [3, 2, 6, 7], [4, 5, 1, 0]] };
const crystal: Scene = (g, w, h, t, mx, my) => {
  wash(g, w, h, [[0, "#cfdcf4"], [0.55, "#eef3fc"], [1, "#dfe6f5"]]);
  halo(g, w * 0.82, h * 0.1, w * 0.5, "255,206,160", 0.65);
  halo(g, w * 0.08, h * 0.85, w * 0.45, "160,190,255", 0.6);
  const all = Array.from({ length: 17 }, (_, i) => {
    const depth = 0.35 + rnd(i + 2) * 0.65, y = 1.25 - ((rnd(i + 7) + t * (0.012 + depth * 0.022)) % 1) * 1.5;
    return { i, depth, x: rnd(i + 4) * w - mx * 120 * depth + Math.sin(t * 0.3 + i) * 18, y: y * h - my * 80 * depth,
      s: Math.min(w, h) * (0.022 + Math.pow(depth, 2.4) * 0.085) };
  }).sort((a, b) => a.depth - b.depth);
  const hues = [[96, 128, 246], [146, 112, 240], [58, 176, 226], [240, 150, 170]];
  for (const c of all) {
    const body = c.i % 3 === 2 ? CUBE : OCT, a = t * (0.22 + rnd(c.i) * 0.3) + c.i, b = t * (0.13 + rnd(c.i + 1) * 0.2) + c.i * 2;
    const pts = body.v.map(([x = 0, y = 0, z = 0]) => {
      const X = x * Math.cos(a) + z * Math.sin(a), Z = z * Math.cos(a) - x * Math.sin(a);
      const Y = y * Math.cos(b) - Z * Math.sin(b), Z2 = y * Math.sin(b) + Z * Math.cos(b), k = 4 / (4 - Z2);
      return [c.x + X * c.s * k, c.y + Y * c.s * k, Z2, X, Y];
    });
    halo(g, c.x + c.s * 0.5, c.y + c.s * 2.2, c.s * 1.7, "70,95,160", 0.13 * c.depth);
    const hue = hues[c.i % 4] ?? [96, 128, 246];
    body.f
      .map((face) => ({ face, z: face.reduce((s, j) => s + pts[j]![2]!, 0) / face.length }))
      .sort((p, q) => p.z - q.z)
      .forEach(({ face }) => {
        const lx = face.reduce((s, j) => s + pts[j]![3]!, 0) / face.length, ly = face.reduce((s, j) => s + pts[j]![4]!, 0) / face.length;
        const light = Math.max(0, Math.min(1, 0.55 - lx * 0.35 - ly * 0.35));
        shape(g, face.map((j) => pts[j]!), `rgba(${hue.map((v) => Math.round(v + (255 - v) * light * 0.85)).join(",")},${0.3 + 0.5 * c.depth})`,
          `rgba(255,255,255,${0.55 + 0.4 * c.depth})`, 1.2);
      });
  }
};

/* 6. retro neon grid, wire mountains and a striped sun */
const grid: Scene = (g, w, h, t, mx, my) => {
  const hz = h * (0.55 + my * 0.05), cx = w * (0.5 - mx * 0.06);
  wash(g, w, h, [[0, "#05010d"], [0.3, "#14042a"], [0.55, "#43105a"], [0.56, "#0a0214"], [1, "#04010a"]]);
  stars(g, w, h, t * 0.3, 90, "255,220,250", 0.42);
  const sr = Math.min(w, h) * 0.19, sy = hz - sr * 1.22;
  halo(g, cx, sy, sr * 2.6, "255,60,160", 0.42);
  g.save();
  g.beginPath();
  g.arc(cx, sy, sr, 0, TAU);
  g.clip();
  const sg = g.createLinearGradient(0, sy - sr, 0, sy + sr);
  sg.addColorStop(0, "#ffe66d");
  sg.addColorStop(0.55, "#ff7a59");
  sg.addColorStop(1, "#ff2d95");
  g.fillStyle = sg;
  g.fillRect(cx - sr, sy - sr, sr * 2, sr * 2);
  g.fillStyle = "#2a0840";
  for (let i = 0; i < 7; i++) {
    const u = (i + ((t * 0.35) % 1)) / 7, y = sy + u * sr;
    g.fillRect(cx - sr, y, sr * 2, 1 + u * sr * 0.075);
  }
  g.restore();
  g.fillStyle = "#0a0214";
  g.fillRect(0, hz, w, h - hz);
  const f = h * 0.62, eye = 1.4, travel = t * 2.2, part = travel % 1, far = 26;
  const P = (x: number, y: number, z: number): Pt => [cx + ((x - mx * 1.6) * f) / z, hz + ((eye - y) * f) / z];
  const high = (x: number, id: number) => {
    const side = Math.max(0, Math.abs(x) - 4.5);
    return side ? Math.min(4.2, side * 0.62) * (0.25 + rnd(Math.round(x) * 57 + id * 13)) : 0;
  };
  for (let r = far; r >= 1; r--) {
    const z = r - part + 0.3, id = Math.floor(travel) + r, fade = Math.max(0, 1 - z / far);
    if (z < 0.5) continue;
    const row: Pt[] = [], back: Pt[] = [];
    for (let x = -16; x <= 16; x += 1) {
      row.push(P(x, high(x, id), z));
      back.push(P(x, high(x, id + 1), z + 1));
    }
    for (let i = 0; i < 32; i++) {
      const hill = Math.abs(i - 15.5) > 4.5;
      shape(g, [row[i]!, row[i + 1]!, back[i + 1]!, back[i]!], hill ? "rgba(18,3,36,.92)" : null,
        hill ? `rgba(110,90,255,${0.15 + 0.6 * fade})` : `rgba(255,45,149,${0.1 + 0.75 * fade})`);
    }
  }
  g.strokeStyle = "rgba(255,120,200,.9)";
  g.lineWidth = 2;
  g.beginPath();
  g.moveTo(0, hz);
  g.lineTo(w, hz);
  g.stroke();
};

export const SCENES: Record<LookName, Scene> = { horizon, city, tunnel, globe, crystal, grid };
