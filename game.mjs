// NEON BREAKER — the tiny browser game, one prompt → one file of logic.
// The same module runs in the browser (index.html) and headless (sim.mjs),
// so the frames in the video are the real game's own state.

export const W = 900;
export const H = 1250;
export const COLS = 8;
export const ROWS = 9;
export const BW = 96;
export const BH = 54;
export const GAP = 12;
export const PAD_Y = 1148;
export const PAD_W = 172;
export const PAD_H = 26;

const rngOf = (seed) => () => {
  seed |= 0;
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

export function create(seed = 7) {
  const rng = rngOf(seed);
  const bricks = [];
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      bricks.push({ x: 24 + c * (BW + GAP), y: 70 + r * (BH + GAP), r, c, alive: 1 });
    }
  }
  const g = {
    rng, bricks, score: 0, combo: 0, best: 0, lives: 3,
    padX: W / 2 - PAD_W / 2, padV: 0,
    ball: { x: W / 2, y: PAD_Y - 300, vx: 0, vy: 0, stuck: 1 },
    parts: [], t: 0, hits: 0, over: 0,
  };
  launch(g, 0.42);
  return g;
}

function launch(g, ax) {
  const speed = 660;
  const a = -Math.PI / 2 + ax * (Math.PI / 3);
  g.ball.vx = Math.cos(a) * speed;
  g.ball.vy = Math.sin(a) * speed;
  g.ball.stuck = 0;
}

function burst(g, x, y, color) {
  for (let i = 0; i < 9; i++) {
    const a = g.rng() * Math.PI * 2;
    const s = 90 + g.rng() * 320;
    g.parts.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, life: 0.42 + g.rng() * 0.3, age: 0, color });
  }
}

export function step(g, dt) {
  if (g.over) return g;
  g.t += dt;
  const b = g.ball;

  // The paddle plays itself: it chases the ball with a little lag, so the
  // demo is a real game rather than a canned replay.
  const target = b.x - PAD_W / 2 + Math.sin(g.t * 2.1) * 26;
  const d = target - g.padX;
  const maxV = 980;
  g.padV = Math.max(-maxV, Math.min(maxV, d * 9));
  g.padX = Math.max(0, Math.min(W - PAD_W, g.padX + g.padV * dt));

  if (b.stuck) return g;

  // Move in small substeps so the ball never tunnels a brick.
  const speed = Math.hypot(b.vx, b.vy);
  const n = Math.max(1, Math.ceil(speed * dt / 8));
  for (let i = 0; i < n; i++) {
    b.x += (b.vx * dt) / n;
    b.y += (b.vy * dt) / n;

    if (b.x < 12) { b.x = 12; b.vx = Math.abs(b.vx); }
    if (b.x > W - 12) { b.x = W - 12; b.vx = -Math.abs(b.vx); }
    if (b.y < 12) { b.y = 12; b.vy = Math.abs(b.vy); }

    if (b.vy > 0 && b.y > PAD_Y - 12 && b.y < PAD_Y + PAD_H + 12 &&
        b.x > g.padX - 12 && b.x < g.padX + PAD_W + 12) {
      b.y = PAD_Y - 12;
      const off = (b.x - (g.padX + PAD_W / 2)) / (PAD_W / 2);
      const a = -Math.PI / 2 + Math.max(-0.9, Math.min(0.9, off)) * (Math.PI / 3);
      b.vx = Math.cos(a) * speed;
      b.vy = Math.sin(a) * speed;
      g.combo = 0;
    }

    for (const br of g.bricks) {
      if (!br.alive) continue;
      if (b.x > br.x - 12 && b.x < br.x + BW + 12 && b.y > br.y - 12 && b.y < br.y + BH + 12) {
        const ox = Math.min(Math.abs(b.x - br.x), Math.abs(b.x - br.x - BW));
        const oy = Math.min(Math.abs(b.y - br.y), Math.abs(b.y - br.y - BH));
        if (ox < oy) b.vx = -b.vx; else b.vy = -b.vy;
        br.alive = 0;
        g.combo++;
        g.best = Math.max(g.best, g.combo);
        g.score += 10 * Math.min(5, g.combo);
        g.hits++;
        burst(g, br.x + BW / 2, br.y + BH / 2, br.r);
        break;
      }
    }

    if (b.y > H + 30) {
      g.lives--;
      g.combo = 0;
      if (g.lives <= 0) { g.over = 1; return g; }
      b.x = W / 2; b.y = PAD_Y - 260; b.stuck = 1;
      setTimeoutLike(g);
      return g;
    }
  }

  for (const p of g.parts) {
    p.age += dt;
    p.x += p.vx * dt;
    p.y += p.vy * dt;
    p.vy += 620 * dt;
    p.vx *= 0.99;
  }
  g.parts = g.parts.filter((p) => p.age < p.life);
  return g;
}

function setTimeoutLike(g) {
  // relaunch after a beat of "stuck" time; deterministic in game time
  g.relaunchAt = g.t + 0.55;
}

export function tick(g, dt) {
  if (g.ball.stuck && g.relaunchAt && g.t >= g.relaunchAt) {
    g.relaunchAt = 0;
    launch(g, (g.rng() - 0.5) * 1.4);
  }
  return step(g, dt);
}
