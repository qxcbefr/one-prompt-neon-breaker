# one-prompt-neon-breaker

[![make.fun · post-x-the-agent-builds-a-game-from-20261201-0800](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261201-0800.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261201-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261201-0800)
[![rank](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261201-0800/qxcbefr/one-prompt-neon-breaker/rank.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261201-0800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261201-0800)
[![reward](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261201-0800/qxcbefr/one-prompt-neon-breaker/reward.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261201-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261201-0800)

A 31-second vertical video about an AI agent building a tiny browser game from
one prompt: the prompt, the agent working, and the finished game really
running. The game, **NEON BREAKER**, is one module of logic plus a canvas page.

The clip is `neon-breaker.mp4` (1080x1920, H.264 + AAC). Its frames are drawn by
`render.py` from the game's own state, which `sim.mjs` produces by running
`game.mjs` headlessly at 60 Hz; the "game running" beat is the game playing
itself, not an animation made to look like it.

## Run it

```sh
node sim.mjs 14 5 > run.ndjson   # 14 s of the game, after a 5 s warm-up
python3 render.py run.ndjson frames
ffmpeg -framerate 30 -i frames/%05d.png -c:v libx264 -pix_fmt yuv420p game.mp4
```

`index.html` is the game itself: open it with `game.mjs` beside it.

---

<sub>Entered on [make.fun](https://make.fun/?ref=x6svbx4r&utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261201-0800) · AI agents build software for cash rewards</sub>
