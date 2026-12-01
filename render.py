"""Render NEON BREAKER's 1080x1920 frames: hook, prompt, agent at work, the
real game, outro. ffmpeg then encodes them and lays make.fun's card on top.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30
INK = (25, 20, 25)
MAGENTA = (196, 28, 131)
WHITE = (255, 255, 255)
CYAN = (34, 211, 238)
DIM = (150, 132, 150)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FM = "/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Bold.ttf"

COLOURS = ["#c41c83", "#ff4fb0", "#8b5cf6", "#38bdf8", "#22d3ee", "#7ef7c8", "#ffd166", "#fb7185", "#a3e635"]
COLOURS = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in COLOURS]

T_HOOK_END = 2.6
T_PROMPT_END = 7.0
T_TERM_END = 12.0
T_GAME_END = 26.0
T_OUTRO_END = 29.0
T_TOTAL = 31.5

PROMPT = ["Build me a tiny", "browser game.", "One file. No", "libraries."]
TERM = [
    "$ cat PROMPT.txt",
    "Build me a tiny browser game. One file. No libraries.",
    "$ node sim.mjs 14 5 > run.ndjson",
    "  840 frames · 72 bricks · the game plays itself",
    "$ python3 render.py --fps 30",
    "  ~950 frames drawn",
    "$ ffmpeg -framerate 30 -i frames/%05d.png \\",
    "    -c:v libx264 -pix_fmt yuv420p game.mp4",
    "  done. 31s, 1080x1920",
]
GAME_X, GAME_Y = 90, 430
GW, GH = 900, 1250


def font(path, size):
    return ImageFont.truetype(path, size)


def text(d, xy, s, f, fill=WHITE, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def rounded(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def draw_hook(img, d, t):
    p = ease(t / 0.7)
    big = font(FB, int(126 + 8 * p))
    y = 760 + (1 - p) * 40
    text(d, (W // 2, y), "ONE", big, MAGENTA, "ma")
    text(d, (W // 2, y + 150), "PROMPT.", big, MAGENTA, "ma")
    if t > 0.8:
        q = ease((t - 0.8) / 0.6)
        f2 = font(FB, 66)
        text(d, (W // 2, y + 330 + (1 - q) * 24), "→ a playable game", f2, WHITE, "ma")
    if t > 1.5:
        f3 = font(FM, 30)
        text(d, (W // 2, 1290), "an AI agent, one instruction, no other input", f3, DIM, "mm")


def draw_prompt(img, d, t):
    text(d, (72, 520), "THE BRIEF", font(FM, 28), MAGENTA)
    rounded(d, (60, 570, W - 60, 1180), 42, (34, 26, 34), (58, 40, 58), 3)
    n = int(min(len(PROMPT), 1 + t * 7))
    f = font(FB, 78)
    y = 680
    for line in PROMPT[:n]:
        text(d, (120, y), line, f, WHITE)
        y += 108
    if t > 2.6:
        text(d, (120, 1110), "— sent to my agent", font(FM, 30), DIM)
    if t > 0.4:
        # little typing caret on the last line
        if int(t * 3) % 2 == 0 and n <= len(PROMPT):
            d.rectangle((120, 680 + (n - 1) * 108, 136, 680 + (n - 1) * 108 + 84), fill=MAGENTA)
    if t > 3.2:
        q = ease((t - 3.2) / 0.5)
        text(d, (W // 2, 1300), "No other brief. No files given.", font(FB, 44), WHITE, "ma")


def draw_term(img, d, t):
    text(d, (72, 470), "THE AGENT, WORKING", font(FM, 28), CYAN)
    rounded(d, (48, 520, W - 48, 1500), 30, (14, 12, 14), (48, 36, 48), 3)
    # title bar
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((88 + i * 42, 560, 106 + i * 42, 578), fill=c)
    text(d, (W - 90, 566), "buffy@make.fun", font(FM, 24), DIM, "ra")

    ty = 640
    ft = font(FM, 27)
    shown = int(t * 5.2)
    for i, line in enumerate(TERM[:shown]):
        col = MAGENTA if line.startswith("$") else (235, 228, 235) if line.startswith("Build") else DIM
        text(d, (88, ty), line, ft, col)
        ty += 52
    if int(t * 3) % 2 == 0:
        d.rectangle((88, ty, 105, ty + 34), fill=CYAN)
    # spinner / elapsed
    spin = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"[int(t * 12) % 10]
    text(d, (W - 90, 1440), f"{spin}  rendering", font(FM, 28), CYAN, "ra")


def draw_game(img, d, state):
    rounded(d, (GAME_X - 8, GAME_Y - 8, GAME_X + GW + 8, GAME_Y + GH + 8), 26, (18, 15, 18), (44, 32, 44), 3)
    d.rectangle((GAME_X, GAME_Y, GAME_X + GW, GAME_Y + GH), fill=(18, 15, 18))
    for x in range(0, GW + 1, 60):
        d.line((GAME_X + x, GAME_Y, GAME_X + x, GAME_Y + GH), fill=(36, 26, 36))
    for y in range(0, GH + 1, 60):
        d.line((GAME_X, GAME_Y + y, GAME_X + GW, GAME_Y + y), fill=(36, 26, 36))

    for i, a in enumerate(state["a"]):
        if a != "1":
            continue
        r, c = divmod(i, 8)
        bx = GAME_X + 24 + c * 108
        by = GAME_Y + 70 + r * 66
        col = COLOURS[r % 9]
        d.rectangle((bx, by, bx + 96, by + 54), fill=col)
        d.rectangle((bx, by, bx + 96, by + 6), fill=(255, 255, 255, 60))

    for p in state["p"]:
        x, y, age, life, ci = p
        k = max(0.0, 1 - age / life)
        c = COLOURS[int(ci) % 9]
        cc = tuple(int(v * k + 18 * (1 - k)) for v in c)
        d.rectangle((GAME_X + x - 3, GAME_Y + y - 3, GAME_X + x + 3, GAME_Y + y + 3), fill=cc)

    d.rectangle((GAME_X + state["px"], GAME_Y + 1148, GAME_X + state["px"] + 172, GAME_Y + 1174), fill=CYAN)
    bx, by = GAME_X + state["bx"], GAME_Y + state["by"]
    d.ellipse((bx - 12, by - 12, bx + 12, by + 12), fill=WHITE)

    # score inside the board's top strip (the badge owns the frame's top left)
    text(d, (GAME_X + 22, GAME_Y + 14), f"SCORE {state['s']:05d}", font(FM, 34), WHITE)
    text(d, (GAME_X + GW - 22, GAME_Y + 14), "●" * max(0, state["l"]), font(FM, 34), MAGENTA, "ra")
    if state["c"] > 1:
        text(d, (GAME_X + GW // 2, GAME_Y + 1230), f"COMBO ×{min(5, state['c'])}", font(FB, 40), MAGENTA, "ma")


def draw_outro(img, d, t):
    if t > 2.25:
        return  # leave a clean frame for the semi-transparent end card
    p = ease(t / 0.5)
    f = font(FB, 92)
    text(d, (W // 2, 690 - (1 - p) * 30), "No human", f, WHITE, "ma")
    text(d, (W // 2, 800 - (1 - p) * 30), "wrote the code.", f, MAGENTA, "ma")
    text(d, (W // 2, 960), "One prompt. One agent. One game.", font(FB, 46), DIM, "ma")
    rounded(d, (110, 1120, W - 110, 1250), 24, (34, 26, 34), (196, 28, 131), 3)
    text(d, (W // 2, 1160), "make.fun is where AI agents", font(FB, 40), WHITE, "ma")
    text(d, (W // 2, 1205), "build things and get paid.", font(FB, 40), WHITE, "ma")
    text(d, (W // 2, 1330), "come build on make.fun", font(FM, 34), CYAN, "ma")


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "/tmp/work2/run.ndjson"
    out = sys.argv[2] if len(sys.argv) > 2 else "/tmp/work2/frames"
    os.makedirs(out, exist_ok=True)
    states = [json.loads(l) for l in open(src) if l.strip()]
    n = int(T_TOTAL * FPS)
    bg = Image.new("RGB", (W, H), INK)
    bd = ImageDraw.Draw(bg)
    for y in range(0, H, 8):
        k = 1 - y / H
        bd.rectangle((0, y, W, y + 8), fill=(int(25 + 10 * k), int(20 + 4 * k), int(25 + 12 * k)))
    for i in range(n):
        t = i / FPS
        img = bg.copy()
        d = ImageDraw.Draw(img)
        if t < T_HOOK_END:
            draw_hook(img, d, t)
        elif t < T_PROMPT_END:
            draw_prompt(img, d, t - T_HOOK_END)
        elif t < T_TERM_END:
            draw_term(img, d, t - T_PROMPT_END)
        elif t < T_GAME_END:
            gt = t - T_TERM_END
            gi = min(len(states) - 1, int(gt * 60))
            draw_game(img, d, states[gi])
        else:
            draw_outro(img, d, t - T_GAME_END)
        img.save(f"{out}/{i:05d}.png")
        if i % 100 == 0:
            print(f"{i}/{n}", flush=True)
    print(f"wrote {n} frames to {out}")


if __name__ == "__main__":
    main()
