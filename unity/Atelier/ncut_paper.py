"""Print seamless paper stocks and near details for Shijingshan. Python 3, Pillow, NumPy."""

from math import cos, sin, tau, atan2, degrees
from pathlib import Path
from random import Random
from struct import pack

import numpy as np
from PIL import Image, ImageDraw

from ncut_foliage import parts

OUT = Path(__file__).resolve().parent.parent / "Assets/Campuses/Resources"
N = 512


def courses(width, height, offset, rng):
    """Staggered joints, folded upper lip and the contact line below it."""
    sheet = Image.new("L", (N, N))
    pen = ImageDraw.Draw(sheet)
    for row, y in enumerate(range(0, N, height)):
        for x in range(-offset * (row % 2), N, width):
            color = rng.randrange(117, 146)
            for a in (x, x + N) if x < 0 else (x,):
                b, t = a + width - 1, y + height - 1
                pen.rectangle((a, y, b, t), color)
                pen.line([(a, t), (a, y), (b, y)], 187, 2)
                pen.line([(a, t), (b, t), (b, y)], 65, 2)
                pen.line([(a + 2, t - 2), (b - 2, t - 2), (b - 2, y + 2)], color - 17)
    return sheet


def grounds(rng, turf):
    sheet = Image.new("L", (N, N), 128)
    pen = ImageDraw.Draw(sheet)
    for _ in range(3900 if turf else 6800):
        x, y = rng.randrange(N), rng.randrange(N)
        tone = rng.choice([56, 85, 109, 151, 167, 198])
        if turf:
            length = rng.randrange(4, 16)
            tip = x + rng.randrange(-8, 10)
            pen.polygon([(x, y), (tip, y - length), (x + 4, y + 1)], tone)
            pen.line([(x + 2, y), (tip, y - length)], 211)
        else:
            pen.line([(x, y), (x + rng.randrange(3), y + 1)], tone)
    return sheet


def skyline(rng):
    """A flat cut-paper reflection. Continuous over the width of a curtain wall."""
    sky = Image.new("RGB", (1024, N))
    pen = ImageDraw.Draw(sky)
    for y in range(N):
        f = max(0, 1 - abs(y - 192) / 210)
        pen.line(
            [(0, y), (1023, y)],
            tuple(int(a + b * f) for a, b in zip((55, 96, 126), (162, 125, 82))),
        )
    for x in range(0, 1024, 64):
        y = rng.randrange(144, 223, 13)
        pen.rectangle(
            (x, y, x + 63, 290), rng.choice(["#8799a1", "#7e959a", "#748d9a"])
        )
        pen.rectangle((x, y, x + 63, y + 3), "#b6bdba")
        for i in range(x + 3, x + 60, 10):
            for j in range(y + 10, 264, 15):
                pen.rectangle((i, j, i + 5, j + 8), "#607581")
    pen.rectangle((0, 250, 1023, N), "#324758")
    for x in (45, 161, 255, 411, 497, 675, 809, 927):
        y = rng.randrange(145, 222)
        pen.polygon([(x - 6, 284), (x, y - 14), (x + 4, 284)], "#384451")
        for _ in range(18):
            a, b = x + rng.randrange(-36, 37), y + rng.randrange(-45, 22)
            r = rng.randrange(14, 44)
            col = rng.choice(["#937455", "#baa361", "#e2c16b", "#8c854b", "#5d765b"])
            for u in (a - 1024, a, a + 1024):
                pen.polygon(
                    [
                        (u - r, b),
                        (u - r // 2, b - r),
                        (u + r // 2, b - r * 2 // 3),
                        (u + r, b),
                        (u, b + r),
                    ],
                    col,
                )
                pen.polygon([(u - r, b), (u - r // 2, b - r), (u, b + r)], "#7c7754")
    shade = Image.new("L", sky.size, 0)
    pen = ImageDraw.Draw(shade)
    for x in range(-1024, 2048, 256):
        for d, w, k in [(0, 41, 39), (51, 9, 55), (103, 75, 19)]:
            a = x + d
            pen.polygon([(a, 0), (a + w, 0), (a + w - 245, N), (a - 245, N)], k)
    return Image.composite(Image.new("RGB", sky.size, "#ddf7ff"), sky, shade)


def stocks():
    rng = Random(1937)
    masks = (
        courses(64, 32, 32, rng),
        courses(128, 64, 0, rng),
        grounds(rng, True),
        grounds(rng, False),
    )
    Image.merge("RGBA", masks).save(OUT / "NcutCourses.png")
    skyline(rng).save(OUT / "NcutSkyline.png")


# Mesh templates use local +Z out of the wall. All dimensions except the
# width/height of rectangular glass and the length of slats are metres.
def template(kind):
    mesh = bytearray()

    def face(ink, a, b, c, d=None):
        for v in (a, b, c, c, d, a) if d is not None else (a, b, c):
            mesh.extend(pack("<3f", *v) + bytes.fromhex(ink) + b"\xff")

    def strip(x, y, z, w, h, ink, depth=0):
        a, b = x - w / 2, x + w / 2
        l, t = y - h / 2, y + h / 2
        face(ink, (a, l, z), (b, l, z), (b, t, z), (a, t, z))
        if depth:
            face("514944", (a, l, z), (a, t, z), (a, t, z - depth), (a, l, z - depth))
            face("796957", (b, t, z), (b, l, z), (b, l, z - depth), (b, t, z - depth))
            face("e1c398", (a, t, z), (b, t, z), (b, t, z - depth), (a, t, z - depth))
            face("493e38", (b, l, z), (a, l, z), (a, l, z - depth), (b, l, z - depth))

    if kind in ("reveal", "blind", "linen"):
        # Folded top and side returns. The original transom remains in front.
        strip(0, 0.463, 0.009, 1, 0.074, "344653")
        strip(-0.474, 0, 0.011, 0.052, 1, "394f5c")
        strip(0.484, 0, 0.012, 0.032, 1, "a2b2ae")
        strip(0, -0.478, 0.017, 1, 0.044, "889fa1", 0.017)
        strip(0, -0.49, 0.019, 1, 0.012, "d5d6c4")
        if kind == "blind":
            for i in range(5):
                y = 0.415 - 0.041 * i
                strip(0, y, 0.014, 0.93, 0.038, "c2b89f")
                strip(0, y + 0.016, 0.016, 0.93, 0.007, "ebe1c9")
        if kind == "linen":
            for s in (-1, 1):
                for i in range(4):
                    x = s * (0.41 - 0.042 * i)
                    face(
                        ("9b8980", "dfb68c", "bba38d", "f3d4a5")[i],
                        (x - 0.017, -0.452, 0.013),
                        (x + 0.026, -0.452, 0.013),
                        (x + 0.026 - s * 0.09, 0.43, 0.013),
                        (x - 0.017 - s * 0.12, 0.43, 0.013),
                    )
    elif kind == "rail":
        # Entrance glazing has two thin safety bands, leaving the original
        # pull handles and lettering exposed.
        strip(0, 0, 0.009, 1, 0.079, "b6d1cd")
        strip(0, -0.075, 0.009, 1, 0.018, "d6af6d")
        for i in range(24):
            x = (i - 11.5) / 24
            face(
                "618188",
                (x - 0.006, 0, 0.014),
                (x, -0.029, 0.014),
                (x + 0.006, 0, 0.014),
                (x, 0.029, 0.014),
            )
    elif kind == "pull":
        for s in [-1, 1]:
            for y in (-0.309, 0.309):
                strip(0.124 * s, y, 0.074, 0.088, 0.066, "774b33", 0.074)
            strip(0.124 * s, 0, 0.093, 0.049, 0.79, "c69252", 0.046)
            strip(0.124 * s - 0.011, 0, 0.095, 0.013, 0.785, "ffe1a0")
    elif kind == "lantern":

        def corner(i, t, r):
            return r * cos(tau * i / 6), t, r * sin(tau * i / 6)

        for i in range(6):
            for y, r in [(-0.28, 0.273), (0.264, 0.35), (-0.192, 0.286)]:
                face(
                    "97643a" if y < 0 else "354452",
                    corner(i, y - 0.018, r),
                    corner(i, y + 0.018, r),
                    corner(i + 1, y + 0.018, r),
                    corner(i + 1, y - 0.018, r),
                )
            face(
                "725435",
                corner(i - 0.067, -0.284, 0.267),
                corner(i - 0.047, 0.285, 0.352),
                corner(i + 0.047, 0.285, 0.352),
                corner(i + 0.067, -0.284, 0.267),
            )
            a = corner(i, -0.28, 0.274)
            b = corner(i, -0.245, 0.276)
            face(
                "ffd579",
                a,
                corner(i - 0.056, -0.28, 0.274),
                b,
                corner(i + 0.056, -0.28, 0.274),
            )
    elif kind == "grate":

        def plate(x, z, y, w, h, ink):
            a, b = x - w / 2, x + w / 2
            c, d = z - h / 2, z + h / 2
            face(ink, (a, y, d), (b, y, d), (b, y, c), (a, y, c))

        plate(0, 0, 0.004, 0.72, 0.363, "726d61")
        plate(0, 0, 0.005, 0.685, 0.33, "a7a18d")
        plate(0, 0, 0.006, 0.635, 0.275, "41464a")
        for i in range(-5, 6):
            plate(i * 0.054, 0, 0.007, 0.026, 0.284, "777971")
            plate(i * 0.054 - 0.009, 0, 0.008, 0.008, 0.284, "b3a489")
        plate(0, 0, 0.009, 0.64, 0.027, "777971")
    elif kind == "fall":
        rng = Random(724)
        for _ in range(8):
            x, z = rng.uniform(-0.48, 0.48), rng.uniform(-0.14, 0.14)
            yaw = rng.random() * tau
            size = rng.uniform(0.048, 0.094)
            base = (x, 0.006, z)
            shade, light = rng.choice(
                [("b8722d", "ebab42"), ("cb9131", "ffd45b"), ("a9502b", "d87b38")]
            )

            def point(t, h):
                return x + size * cos(yaw + t), h, z + size * sin(yaw + t)

            face(shade, base, point(-0.82, 0.014), point(-0.48, 0.03), point(0, 0.012))
            face(light, base, point(0, 0.012), point(0.44, 0.033), point(0.84, 0.013))
    elif kind == "seat":
        for x in (-0.383, 0.383):
            for i in range(8):

                def rim(j, r):
                    return x + r * cos(tau * j / 8) / 3, 0.006, r * sin(tau * j / 8)

                face(
                    "563e33",
                    rim(i, 0.031),
                    rim(i + 1, 0.031),
                    rim(i + 1, 0.018),
                    rim(i, 0.018),
                )
                face("d9aa73", (x, 0.008, 0), rim(i, 0.018), rim(i + 1, 0.018))
        for z in (-0.091, 0.089):
            face(
                "dd9757",
                (-0.49, 0.004, z),
                (0.49, 0.004, z),
                (0.49, 0.004, z + 0.007),
                (-0.49, 0.004, z + 0.007),
            )
    else:
        raise ValueError(kind)
    return mesh


GLASS = set(
    "476878 5a7a88 628294 37586b 54778a 33566a 3a6175 496674 436e7d 4e7685 35586a 426778 324e5d 385364 56767c 55717c 597889 728e9b 547380 446572 394e60".split()
)
DOORS = {"345461", "224553", "4c7680", "315365", "304858"}
REACH = {
    "reveal": 32,
    "blind": 32,
    "linen": 32,
    "pull": 24,
    "rail": 26,
    "seat": 14,
    "fall": 18,
    "grate": 22,
    "lantern": 26,
}


def kerbs(faces, ink, add):
    # Internal triangulation edges cancel pairwise. Only print a grate or a
    # handful of windfall if the whole patch fits inside one level road face.
    edges = {}
    road = {"878981", "858780", "949594", "989491", "9b9890", "70797e"}
    for tri, tone in zip(faces, ink):
        if (
            tone not in road
            or np.ptp(tri[:, 1]) > 0.0001
            or not 0.002 < tri[0, 1] < 0.025
        ):
            continue
        for i in range(3):
            a, b, c = tri[i], tri[i - 1], tri[i - 2]
            key = tuple(sorted((tuple(a), tuple(b))))
            edges[key] = None if key in edges else (a, b, c)
    rng = Random(462)
    for edge in edges.values():
        if not edge:
            continue
        a, b, c = edge
        length = np.linalg.norm(b - a)
        if length < 5:
            continue
        axis = (b - a) / length
        up = np.array([-axis[2], 0, axis[0]])
        if (c - a) @ up < 0:
            up = -up
        height = (c - a) @ up
        if height < 1:
            continue
        # At both depths, intersect a line parallel to AB with AC and BC.
        end = (c - a) @ axis
        left = max(0, end * 0.76 / height) + 0.65
        right = length + min(0, (end - length) * 0.76 / height) - 0.65
        t = left + rng.uniform(0.6, 2)
        while t < right:
            kind = "grate" if rng.random() < 0.22 else "fall"
            centre = (
                a
                + t * axis
                + (0.46 if kind == "grate" else rng.uniform(0.38, 0.55)) * up
            )
            add(kind, centre, 1, 1, degrees(atan2(-axis[2], axis[0])))
            t += rng.uniform(3.8, 8.1)


def trim():
    groups = {kind: [] for kind in REACH}
    rng = Random(202612)

    def add(kind, at, w=1, h=1, yaw=0):
        groups[kind].append(pack("<7f", *at, w, h, 1, yaw))

    for name, faces, ink in parts("NcutHalls", "Card"):
        size = np.ptp(faces, axis=1)
        heights = size[:, 1]
        widths = np.hypot(size[:, 0], size[:, 2])
        mask = (heights > 0.85) & (widths > 0.38) & (faces[:, :, 1].min(1) < 13)
        last = -1
        for i in np.flatnonzero(mask):
            tone = ink[i]
            entrance = (
                name == "Hui" and tone == "253845" and abs(widths[i] - 13.3) < 0.015
            ) or (
                name == "Gymnasium"
                and tone == "23374b"
                and abs(widths[i] - 9.21) < 0.015
            )
            if (
                i <= last
                or (tone not in GLASS | DOORS and not entrance)
                or i + 1 >= len(ink)
                or ink[i + 1] != tone
            ):
                continue
            tri = faces[i]
            points = np.unique(faces[i : i + 2].reshape(-1, 3), axis=0)
            if len(points) != 4:
                continue
            normal = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            if abs(normal[1]) > 0.001:
                continue
            w, h = widths[i], heights[i]
            if abs(np.linalg.norm(normal) - w * h) > 0.001:
                continue
            centre = points.mean(0)
            yaw = degrees(atan2(normal[0], normal[2]))
            last = i + 1
            if entrance:
                centre[1] += 1.42 - h * 0.5
                add("rail", centre, w - 0.14, 1, yaw)
                centre[1] -= 0.24
                add("pull", centre, 1, 1, yaw)
            elif tone in GLASS and w < 3.1 and h < 3.1:
                kind = rng.choices(["reveal", "blind", "linen"], [69, 23, 8])[0]
                add(kind, centre, w, h, yaw)
            elif (
                tone in DOORS
                and 2.3 <= w <= 12
                and 2.4 < h < 4.7
                and centre[1] - h * 0.5 < 1.8
            ):
                low = centre[1] - h * 0.5
                centre[1] = low + 1.29
                add("rail", centre, w - 0.1, 1, yaw)
                if tone == "345461":
                    centre[1] = low + 1.08
                    add("pull", centre, 1, 1, yaw)

    for _, faces, ink in parts("NcutGardens", "Kraft"):
        kerbs(faces, ink, add)
    for name, faces, ink in parts("NcutGardens", "Card"):
        kerbs(faces, ink, add)
        last = -1
        for i, tone in enumerate(ink):
            if i <= last:
                continue
            if tone == "ffdf92":
                # Existing six-sided shade, including both end caps.
                if ink[i : i + 20] != [tone] * 20:
                    continue
                shade = faces[i : i + 20].reshape(-1, 3)
                if not np.allclose(
                    np.ptp(shade, axis=0), (0.668, 0.61, 0.579), atol=0.025
                ):
                    continue
                add("lantern", (shade.min(0) + shade.max(0)) * 0.5)
                last = i + 19
            elif tone == "ac5d33":
                plank = faces[i : i + 12].reshape(-1, 3)
                if ink[i : i + 12] != [tone] * 12:
                    continue
                extent = np.ptp(plank, axis=0)
                if not np.allclose(extent, (3.01, 0.097, 0.223), atol=0.025):
                    continue
                at = (plank.min(0) + plank.max(0)) * 0.5
                at[1] = plank[:, 1].max()
                add("seat", at, extent[0])
                last = i + 11

    with (OUT / "NcutTrim.bytes").open("wb") as f:
        f.write(pack("<4si", b"NCF1", len(groups)))
        for kind, poses in groups.items():
            mesh = template(kind)
            assert poses and len(mesh) % 48 == 0, kind
            f.write(pack("<B", len(kind)) + kind.encode())
            f.write(pack("<iii", REACH[kind], len(mesh) // 16, len(poses)))
            f.write(mesh)
            f.writelines(poses)
            print(kind, len(poses), len(mesh) // 48, "triangles")


if __name__ == "__main__":
    stocks()
    trim()
