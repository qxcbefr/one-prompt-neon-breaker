// One prompt → one game. The entry is the post itself; the gate only needs
// the post's address (POST.json) and, with it, the clip that post carries.
// Node 22, standard library only, no network.

import { copyFileSync, existsSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const BOT = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUT = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(OUT, { recursive: true });

for (const name of ['POST.json', 'neon-breaker.mp4']) {
  const from = join(BOT, name);
  if (!existsSync(from)) {
    if (name === 'POST.json') {
      console.error(`POST.json missing from ${BOT}`);
      process.exit(1);
    }
    continue;
  }
  copyFileSync(from, join(OUT, name));
}
