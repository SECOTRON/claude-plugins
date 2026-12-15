# Confidential: for internal use only.
"""Render PNG previews: every printed part, plus exploded tablet and dock views
with the module placeholders. Uses trimesh + matplotlib (no OpenGL needed).

Usage: python preview.py [stl_dir] [out_dir]
"""

import sys
import tempfile
from pathlib import Path

import cadquery as cq
import matplotlib

matplotlib.use("Agg")
import humai_alpha as ha  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

PARTS = [
    ("tablet_bezel", "Tablet bezel (front)", 65, -90),
    ("light_ring", "Light ring (translucent)", 35, -60),
    ("tablet_shell", "Tablet shell (inside)", 65, -100),
    ("tablet_hatch", "Battery hatch", 40, -60),
    ("loop_clip", "Loop clip", 35, -50),
    ("dock_shell", "Dock shell", 25, -55),
    ("dock_base", "Dock base (top)", 55, -60),
    ("bay_hatch", "Plug-in bay hatch", 40, -60),
    ("sensor_chamber", "Sensor chamber", 30, -50),
]
HOUSING = "#c9c4bb"
RING = "#e9eef2"
MODULE = "#4f8fc0"


def mesh_of(wp, tmp, name):
    path = Path(tmp) / f"{name}.stl"
    cq.exporters.export(wp, str(path), tolerance=0.2, angularTolerance=0.4)
    return trimesh.load(path)


def draw(ax, meshes, title, elev, azim, alpha=1.0):
    light = np.array([0.3, 0.5, 0.8])
    light /= np.linalg.norm(light)
    lo = np.min([m.bounds[0] for m, _ in meshes], axis=0)
    hi = np.max([m.bounds[1] for m, _ in meshes], axis=0)
    for mesh, color in meshes:
        tris = mesh.vertices[mesh.faces]
        shade = 0.35 + 0.65 * np.clip(mesh.face_normals @ light, 0, 1)
        base = np.array(matplotlib.colors.to_rgb(color))
        cols = np.clip(base[None, :] * shade[:, None], 0, 1)
        ax.add_collection3d(
            Poly3DCollection(tris, facecolors=cols, edgecolors="none", alpha=alpha)
        )
    c, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r)
    ax.set_ylim(c[1] - r, c[1] + r)
    ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=11)


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "out")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).parent / "preview")
    out.mkdir(parents=True, exist_ok=True)

    fig = plt.figure(figsize=(16, 15), dpi=100)
    for i, (name, title, elev, azim) in enumerate(PARTS):
        ax = fig.add_subplot(3, 3, i + 1, projection="3d")
        draw(
            ax,
            [
                (
                    trimesh.load(src / f"{name}.stl"),
                    RING if name == "light_ring" else HOUSING,
                )
            ],
            title,
            elev,
            azim,
        )
    fig.suptitle("Humai Lean hybrid alpha v0.2 - printed parts", fontsize=15)
    fig.tight_layout()
    fig.savefig(out / "alpha-v0.2-parts.png")

    with tempfile.TemporaryDirectory() as tmp:
        # exploded tablet: shell, modules, ring (+25 mm), bezel and its modules (+50 mm)
        on_bezel = ha.TABLET_ON_BEZEL
        meshes = [(trimesh.load(src / "tablet_shell.stl"), HOUSING)]
        ring = trimesh.load(src / "light_ring.stl")
        ring.apply_translation((0, 0, 25))
        bezel = trimesh.load(src / "tablet_bezel.stl")
        bezel.apply_translation((0, 0, 50))
        meshes += [(ring, RING), (bezel, HOUSING)]
        for name, wp in ha.tablet_modules().items():
            m = mesh_of(wp, tmp, f"t_{name}".replace(" ", "_"))
            if name in on_bezel:
                m.apply_translation((0, 0, 50))
            elif name == "LED strip":
                m.apply_translation((0, 0, 25))
            meshes.append((m, MODULE))
        fig = plt.figure(figsize=(14, 10), dpi=100)
        draw(
            fig.add_subplot(1, 1, 1, projection="3d"),
            meshes,
            "Tablet, exploded (blue = bought modules)",
            22,
            -70,
        )
        fig.tight_layout()
        fig.savefig(out / "alpha-v0.2-tablet-exploded.png")

        # exploded dock: shell up 40 mm, base with its modules at 0
        shell = trimesh.load(src / "dock_shell.stl")
        shell.apply_translation((0, 40, 0))
        meshes = [(shell, HOUSING)]
        for name in ("dock_base", "bay_hatch", "sensor_chamber"):
            meshes.append((trimesh.load(src / f"{name}.stl"), HOUSING))
        for name, wp in ha.dock_modules().items():
            m = mesh_of(wp, tmp, f"d_{name}".replace(" ", "_"))
            if name not in ha.DOCK_ON_BASE:
                m.apply_translation((0, 40, 0))
            meshes.append((m, MODULE))
        for mesh, _ in meshes:  # dock is modelled y-up; swap to z-up for matplotlib
            mesh.apply_transform(
                trimesh.transformations.rotation_matrix(np.pi / 2, (1, 0, 0))
            )
        fig = plt.figure(figsize=(14, 10), dpi=100)
        draw(
            fig.add_subplot(1, 1, 1, projection="3d"),
            meshes,
            "Dock, exploded (blue = bought modules)",
            25,
            -60,
        )
        fig.tight_layout()
        fig.savefig(out / "alpha-v0.2-dock-exploded.png")
    print(out)


if __name__ == "__main__":
    main()
