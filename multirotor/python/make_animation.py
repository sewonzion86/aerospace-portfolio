"""Draw the flight to a point as an animation.  python make_animation.py"""
import glob
import io
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image

import multirotor as m

INK, MUTE, GRID, BLUE, COPPER, GREY = "#1B2530", "#5B6670", "#E3E7EB", "#1B5E9B", "#C4561B", "#8A949D"
for f in glob.glob("/usr/share/fonts/**/FiraSans-*.ttf", recursive=True):
    font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Fira Sans" if any("Fira Sans" == f.name for f in font_manager.fontManager.ttflist) else "DejaVu Sans",
                     "font.size": 9, "text.color": INK, "axes.edgecolor": "#AEB7BF", "xtick.color": MUTE, "ytick.color": MUTE,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "axes.axisbelow": True,
                     "axes.titlelocation": "left", "axes.titlesize": 10})
HEAT = LinearSegmentedColormap.from_list("thrust", ["#BFD3E6", BLUE, COPPER])
GOAL = (3.0, 2.0)
T, X, F = m.simulate(4, command=(1, 0, 0, 0.2), goto=GOAL, t_step=0.4, t_end=7.0)
ring = np.linspace(0, 2 * np.pi, 25)
shots = []
for k in np.unique(np.append(np.arange(0, len(T), 40), len(T) - 1)):
    fig = plt.figure(figsize=(8.6, 4.5), dpi=100)
    a = fig.add_axes((.02, -.03, .60, 1.06), projection="3d")
    a.set(xlim=(-.45, 3.4), ylim=(2.5, -.3), zlim=(0, 1.5), xticks=(0, 1, 2, 3), yticks=(0, 1, 2), zticks=(0, .5, 1, 1.5))
    a.set_box_aspect((3.4, 2.6, 1.5), zoom=.90)
    a.view_init(24, -112)
    a.set_xlabel("north (m)", labelpad=4), a.set_ylabel("east (m)", labelpad=4), a.set_zlabel("height (m)", labelpad=0)
    a.tick_params(labelsize=8, pad=0)
    a.plot(X[:k + 1, 0], X[:k + 1, 1], -X[:k + 1, 2], color=BLUE, lw=1.4)
    a.plot(X[:k + 1, 0], X[:k + 1, 1], 0 * X[:k + 1, 2], color="#C9D0D6", lw=1.2)
    a.plot(*[[g] for g in GOAL], [1.0], "+", color=COPPER, ms=13, mew=1.8)
    R, p = m.rotation(*X[k, 3:6]), X[k, :3]
    earth = lambda b: (p[:, None] + R @ b) * np.array([[1], [1], [-1]])
    for i in range(4):
        w, L = np.pi / 2 * i, 2 * m.ARM                       # drawn at twice its real size
        c = np.array([np.cos(w), np.sin(w), 0]) * L
        a.plot(*earth(np.array([[0, 0, 0], c]).T), color=INK, lw=2.4)
        a.plot(*earth(np.array([c[0] + .17 * np.cos(ring), c[1] + .17 * np.sin(ring), 0 * ring - .02])), color=HEAT((F[k, i] - .9) / .9), lw=2.2)
    for j, (title, lines, top) in enumerate((("Position (m)", ((X[:, 0], BLUE, "north, target 3 m"), (X[:, 1], COPPER, "east, target 2 m"), (-X[:, 2], GREY, "height, target 1 m")), 3.6),
                                             ("Thrust of the four motors (N)", tuple((F[:, i], c, n) for i, (c, n) in enumerate(((BLUE, "front"), (COPPER, "right"), (GREY, "back"), ("#4E9A78", "left")))), 2.0))):
        b = fig.add_axes((.665, .59 - .48 * j, .315, .33))
        for y, c, n in lines:
            b.plot(T[:k + 1], y[:k + 1], color=c, lw=1.5)
        b.set(xlim=(0, 7), ylim=(0, top))
        b.set_title(title)
        b.tick_params(labelsize=8)
        if j == 0:
            for y, c, n in lines:
                b.text(6.95, y[-1] + .09, n, ha="right", va="bottom", fontsize=8, color=c if c != GREY else MUTE)
        else:
            b.set_xlabel("Time (s)")
            b.legend([plt.Line2D([], [], color=c, lw=1.8) for _, c, _ in lines], [n for *_, n in lines], ncol=4, fontsize=7.5, frameon=False,
                     handlelength=1, columnspacing=.9, handletextpad=.4, loc="lower center")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100, facecolor="white")
    plt.close(fig)
    shots.append(Image.open(buf).convert("RGB"))
keep = [INK, BLUE, COPPER, GREY, GRID, "#4E9A78", "#FFFFFF", "#BFD3E6", "#6D9AC4", "#935B57"]
rest = shots[len(shots) // 2].quantize(118, method=Image.Quantize.MEDIANCUT).getpalette()[:354]
pal = Image.new("P", (1, 1))
pal.putpalette([int(c[i:i + 2], 16) for c in keep for i in (1, 3, 5)] + rest)
imgs = [s.quantize(palette=pal, dither=Image.Dither.NONE) for s in shots]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images", "flight_to_a_point.gif")
imgs[0].save(out, save_all=True, append_images=imgs[1:], duration=[80] * (len(imgs) - 1) + [2200], loop=0, optimize=False)
print(len(imgs), "frames,", os.path.getsize(out) // 1024, "kB")
