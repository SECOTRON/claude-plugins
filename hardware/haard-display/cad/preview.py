"""Render quick PNG previews of the exported STL parts (trimesh + matplotlib).

Usage: python preview.py [stl_dir] [out_png]
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

VIEWS = [
    ("tablet_bezel", "Tablet bezel (front)", 70, -90),
    ("tablet_shell", "Tablet shell (back)", -60, -110),
    ("dock_shell", "Dock shell", 25, -55),
    ("dock_base", "Dock base (underside)", -50, -60),
    ("tablet_hatch", "Battery / M.2 hatch", 60, -70),
    ("loop_clip", "Loop clip", 35, -50),
]


def draw(ax, mesh, title, elev, azim, color="#c9c4bb"):
    tris = mesh.vertices[mesh.faces]
    normals = mesh.face_normals
    light = np.array([0.3, 0.5, 0.8])
    light /= np.linalg.norm(light)
    shade = 0.35 + 0.65 * np.clip(normals @ light, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(color))
    cols = np.clip(base[None, :] * shade[:, None], 0, 1)
    pc = Poly3DCollection(tris, facecolors=cols, edgecolors="none", linewidths=0)
    ax.add_collection3d(pc)
    lo, hi = mesh.bounds
    c = (lo + hi) / 2
    r = (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r)
    ax.set_ylim(c[1] - r, c[1] + r)
    ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=11)


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "out")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else src / "preview.png")
    fig = plt.figure(figsize=(15, 10), dpi=110)
    for i, (name, title, elev, azim) in enumerate(VIEWS):
        mesh = trimesh.load(src / f"{name}.stl")
        ax = fig.add_subplot(2, 3, i + 1, projection="3d")
        draw(ax, mesh, title, elev, azim)
    fig.suptitle("Haard Lean hybrid alpha - printed parts", fontsize=14)
    fig.tight_layout()
    fig.savefig(out)
    print(out)


if __name__ == "__main__":
    main()
