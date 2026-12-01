// Headless run of NEON BREAKER: 60 steps a second, one JSON line a frame.
// The video's "game running" frames come from this, so they are the game's
// own state, not an animation drawn to look like it.
import { create, tick, COLS, ROWS, W, H } from './game.mjs';

const g = create(20261201);
const dt = 1 / 60;
const SECONDS = Number(process.argv[2] ?? 15);
const WARM = Number(process.argv[3] ?? 0);
for (let i = 0; i < WARM * 60; i++) tick(g, dt);
const lines = [];
for (let f = 0; f < SECONDS * 60; f++) {
  tick(g, dt);
  const alive = g.bricks.map((b) => b.alive).join('');
  lines.push(JSON.stringify({
    f,
    bx: +g.ball.x.toFixed(2), by: +g.ball.y.toFixed(2),
    px: +g.padX.toFixed(2),
    a: alive,
    s: g.score, c: g.combo, l: g.lives, o: g.over,
    p: g.parts.map((p) => [+p.x.toFixed(0), +p.y.toFixed(0), +p.age.toFixed(2), +p.life.toFixed(2), p.color]),
  }));
  if (g.over) break;
}
process.stdout.write(lines.join('\n') + '\n');
