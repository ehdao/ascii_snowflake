import shutil, sys, time
import numpy as np
import snowflake as mod

cols, rows = shutil.get_terminal_size()
rows -= 2        # leave room for HUD line
# shrink the flake if the terminal is too small, but don't shrink the snow
mod.SCALE = min(mod.SCALE, cols / 2.3, rows / 1.15)
mod.setup(cols, rows)

rng = np.random.default_rng(1)
pick = rng.random((rows, cols))         # fixed per cell choice within letter group
levels = mod.LEVELS
n = len(levels)

def render(lum, rgb):
    idx = np.clip((lum * n).astype(int), 0, n - 1)
    rgb = (np.clip(rgb, 0, 255).astype(int) // 8) * 8       # quantize to cut escape codes
    lines = []
    for i in range(rows):
        out, prev = [], None
        for j in range(cols):
            grp = levels[idx[i, j]]
            ch = grp[int(pick[i,j] * len(grp))]
            if ch != " ":
                c = tuple(rgb[i, j])
                if c != prev:
                    out.append("\x1b[38;2;%d;%d;%dm" % c)
                    prev = c
            out.append(ch)
        lines.append("".join(out))
    return "\n".join(lines)

sys.stdout.write("\x1b[?25l\x1b[2J")        # hide cursor, clear screen
try:
    start = time.time()
    while True:
        t = (time.time() - start) % mod.DURATION
        lum, rgb, hud = mod.frame(t)
        acc = "\x1b[38;2;%d;%d;%dm" % mod.ACCENT
        sys.stdout.write("\x1b[H" + render(lum, rgb) + "\x1b[0m\n"
                         + acc + "  |  ".join(hud) + f"  |  t={t:5.1f}s\x1b[0m\x1b[K")
        sys.stdout.flush()
        time.sleep(max(0, 1 / mod.FPS - 0.001))
except KeyboardInterrupt:
    pass
finally:
    sys.stdout.write("\x1b[0m\x1b[?25h\n")