import ctypes as C
import io
import struct
import subprocess
from base64 import b64encode
from math import cos, pi
from pathlib import Path

from PIL import Image

root = Path("TangHePop")
out = root / "cursors"
out.mkdir(parents=True, exist_ok=True)
(root / "index.theme").write_text(
    "[Icon Theme]\nName=TangHePop · 棠棠与小鹤 · 糖果版\nComment=A chestnut-haired girl and a little red-crowned crane\nInherits=breeze_cursors,Adwaita\n"
)
lib = C.CDLL("libXcursor.so.1")
lib.XcursorFilenameLoadImages.restype = C.c_void_p


def pack(*values):
    return struct.pack(f"<{len(values)}I", *values)


sizes = [24, 30, 32, 36, 40, 48, 60, 64, 96]
sheet = Image.new("RGB", (720, 240))
for i in range(12):
    sheet.paste(
        "#fff5e9" if i < 6 else "#223738",
        ((i % 6) * 120, i // 6 * 120, (i % 6 + 1) * 120, i // 6 * 120 + 120),
    )

poses = [b64encode(Path(f"poses/{i}.png").read_bytes()).decode() for i in range(9)]


def render(f, n):
    k, b, y = f
    # Keep the top left bun clear of the hotspot and the tool glyph.
    side = 48 if k < 7 else 52
    x = 64 - side
    top = 49 + y - side
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{n * 3}" height="{n * 3}" viewBox="0 0 64 64" stroke-linejoin="round" stroke-linecap="round"><image x="{x}" y="{top}" width="{side}" height="{side}" xlink:href="data:image/png;base64,{poses[k]}"/>{b}</svg>'''
    return Image.open(
        io.BytesIO(subprocess.check_output(["rsvg-convert"], input=svg.encode()))
    ).resize((n, n), Image.Resampling.LANCZOS)


# Legacy X11 names and toolkit-specific aliases share one Xcursor per shape.
aliases_by_name = {
    "default": "wayland-cursor",
    "progress": "00000000000000020006000e7e9ffc3f 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599",
    "pointer": "link 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106",
    "help": "whats_this left_ptr_help 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b",
    "not-allowed": "dnd-no-drop circle pirate x-cursor 03b6e0fcb3499374a867c041f52298f0",
    "text": "ibeam",
    "alias": "3085a0e285430894940527032f8b26df 640fb0e74195791501fd1ed57b41487f a2a266d0498c3104214a47bd64ab0fc8",
    "move": "size_all 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f fcf21c00b30f7e3f83fe0dfd12e71cff",
    "copy": "1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872 b66166c04f8c3109214a4fbd64a50fc8",
    "crosshair": "plus",
    "ew-resize": "split_h size_hor size-hor h_double_arrow",
    "ns-resize": "split_v size_ver size-ver v_double_arrow 00008160000006810000408080010102",
    "nwse-resize": "size_fdiag size-fdiag",
    "nesw-resize": "size_bdiag size-bdiag",
}


def make(names, b, h=(32, 32)):
    names += " " + aliases_by_name.get(names.split()[0], "")
    name, *aliases = names.split()
    frames = b if isinstance(b, list) else [b]
    chunks = []
    toc = []
    pos = 16 + 12 * len(sizes) * len(frames)
    for n in sizes:
        for j, f in enumerate(frames):
            im = render(f, n)
            if n == 96 and name in ("wait", "progress"):
                animated[j].paste(im, (12 if name == "wait" else 132, 12), im)
            if n == 64 and not j and name in preview:
                i = preview.index(name)
                native.paste(im, (14 + i % 6 * 92, 14 + i // 6 * 92), im)
            if n == 30 and not j and name in preview[:6]:
                small.paste(im, (15 + 60 * preview.index(name), 15), im)
            if n == 96 and not j and name in preview:
                i = preview.index(name)
                sheet.paste(im, (12 + i % 6 * 120, 12 + i // 6 * 120), im)
            chunk = pack(
                36, 0xFFFD0002, n, 1, n, n, *[int(x * n / 64) for x in h], 85
            ) + im.convert("RGBa").tobytes("raw", "BGRa")
            toc.append(pack(0xFFFD0002, n, pos))
            chunks.append(chunk)
            pos += len(chunk)
    p = out / name
    p.write_bytes(b"Xcur" + pack(16, 65536, len(toc)) + b"".join(toc + chunks))
    for a in aliases:
        if not (out / a).is_symlink():
            (out / a).symlink_to(name)
    for a in names.split():
        for n in sizes:
            ptr = lib.XcursorFilenameLoadImages(bytes(out / a), n)
            assert ptr and C.c_int.from_address(ptr).value == len(frames)
            lib.XcursorImagesDestroy(C.c_void_p(ptr))


animated = [Image.new("RGB", (240, 120), "#223738") for _ in range(12)]
native = Image.new("RGB", (552, 184), "#ffefe7")
native.paste("#263b3a", (0, 92, 552, 184))
small = Image.new("RGB", (360, 60), "#ffefe7")
preview = [
    "default",
    "pointer",
    "text",
    "help",
    "context-menu",
    "grabbing",
    "wait",
    "progress",
    "move",
    "ew-resize",
    "zoom-in",
    "not-allowed",
]


def mark(d, c="#00a99a", fill=False):
    return "".join(
        f'<path d="{d}" fill="{c if fill else "none"}" stroke="{col}" stroke-width="{w}"/>'
        for col, w in [("#4a203b", 7), ("white", 5.5), (c, 1 if fill else 2.8)]
    )


coral = "#f44368"
a = mark("M4 4L24 12L14 15L11 24Z", coral, True)


def add(names, k, b, h=(15, 15)):
    make(names, (k, b, 15), h)


add("default left_ptr arrow top_left_arrow", 0, a, (3, 3))
add(
    "pointer hand1 hand2 pointing_hand",
    1,
    '<g transform="scale(.76)">'
    + mark(
        "M10 17V6Q13 1 15 6V12Q17 10 19 13Q22 12 24 16L22 25H12L5 16Q5 12 10 17Z",
        "#00a99a",
        True,
    )
    + "</g>",
    (9, 3),
)
for i, name in enumerate(["text xterm", "vertical-text"]):
    add(
        name,
        2,
        f'<g transform="rotate({-90 * i} 11 11)">'
        + mark("M6 4H16M11 4V24M6 24H16")
        + "</g>",
        (14, 11) if i else (11, 14),
    )
add(
    "crosshair cross cross_reverse diamond_cross tcross cell",
    7,
    mark("M4 15H26M15 4V26"),
)
add(
    "move fleur all-scroll all-resize dnd-move",
    7,
    mark(
        "M4 15H26M15 4V26M8 11L4 15L8 19M22 11L26 15L22 19M11 8L15 4L19 8M11 22L15 26L19 22"
    ),
)
for i, names in enumerate(
    [
        "ew-resize col-resize e-resize w-resize left_side right_side sb_h_double_arrow",
        "nwse-resize nw-resize se-resize top_left_corner bottom_right_corner bd_double_arrow",
        "ns-resize row-resize n-resize s-resize top_side bottom_side sb_v_double_arrow",
        "nesw-resize ne-resize sw-resize top_right_corner bottom_left_corner fd_double_arrow",
    ]
):
    add(
        names,
        7,
        f'<g transform="rotate({45 * i} 15 15)">'
        + mark("M4 15H26M10 9L4 15L10 21M20 9L26 15L20 21")
        + "</g>",
    )
add("grab openhand", 7, mark("M9 16V8M13 14V5M17 14V6M21 14V9M5 15L11 24H20L23 15"))
add(
    "grabbing closedhand",
    6,
    '<g transform="scale(.76)">'
    + mark(
        "M6 17V12Q6 9 10 10V8Q12 5 15 8Q18 6 20 10Q24 9 24 14L22 23H11L5 17Q4 14 12 15L15 17Z",
        coral,
        True,
    )
    + '<path d="M10 10V13M15 8V12M20 10V13M6 16L12 15L15 17" fill="none" stroke="white" stroke-width="1.6"/></g>',
    (11, 11),
)
for i in range(2):
    add(
        ["zoom-in", "zoom-out"][i],
        4,
        mark(
            "M19 11A8 8 0 0 1 3 11A8 8 0 0 1 19 11ZM17 17L21 21M8 11H14"
            + ("" if i else "M11 8V14")
        ),
        (11, 11),
    )
add(
    "not-allowed no-drop forbidden crossed_circle X_cursor dnd-none",
    5,
    mark("M22 13A9 9 0 0 1 4 13A9 9 0 0 1 22 13ZM7 7L19 19", coral),
    (13, 13),
)
for names, k, d in [
    ("copy dnd-copy", 6, "M6 15H24M15 6V24"),
    ("alias dnd-link", 1, "M5 24Q5 11 24 11M17 5L24 11L17 18"),
    ("help question_arrow dnd-ask", 4, "M8 10C8 1 23 1 22 10Q22 13 15 17V18M15 24V25"),
    (
        "context-menu",
        5,
        "M10 3Q12 11 4 10M18 3Q16 11 24 10M10 24Q12 16 4 17M18 24Q16 16 24 17",
    ),
]:
    add(
        names,
        k,
        a
        + '<g transform="translate(22 0) scale(.57)">'
        + mark(d, coral if k == 5 else "#00a99a")
        + "</g>",
        (3, 3),
    )
for i, name in enumerate(["wait watch", "progress left_ptr_watch half-busy"]):
    frames = []
    for j in range(12):
        ring = (
            f'<g transform="rotate({30 * j} 15 15)">'
            + mark("M24 15A9 9 0 1 1 15 6")
            + '<circle cx="21.36" cy="8.64" r="2.6" fill="#ff6361" stroke="white" stroke-width="1.2"/>'
            + "</g>"
        )
        frames.append(
            (
                8 if i else 3,
                a + '<g transform="translate(24 0) scale(.75)">' + ring + "</g>"
                if i
                else '<g transform="scale(.8)">' + ring + "</g>",
                14.3 + 1.25 * cos(2 * pi * j / 12),
            )
        )
    make(name, frames, (3, 3) if i else (12, 12))
# The marker changes direction. Only its tip is the click target.
for direction, angle, tip in [
    ("right_ptr", 90, (27, 3)),
    ("center_ptr up-arrow", 45, (15, 2)),
    ("right-arrow", 135, (28, 15)),
    ("down-arrow", 225, (15, 28)),
    ("left-arrow", 315, (2, 15)),
]:
    add(
        direction,
        0,
        f'<g transform="translate(15 15) rotate({angle}) scale({1 if angle == 90 else 0.8}) translate(-15 -15)">'
        + a
        + "</g>",
        tip,
    )

add(
    "pencil draft",
    2,
    mark("M4 26L6 19L20 5L25 10L11 24Z", coral, True)
    + '<path d="M16 9L21 14M6 19L11 24" stroke="white" stroke-width="2"/>',
    (4, 26),
)
add(
    "color-picker",
    4,
    mark("M4 25L7 18L16 9L21 14L12 23Z") + mark("M15 7L20 3L26 9L22 14Z", coral, True),
    (4, 25),
)

sheet.save("pop.png")
small.save("pop30.png")
native.save("pop64.png")
animated[0].save(
    "waiting.webp",
    save_all=True,
    append_images=animated[1:],
    duration=85,
    loop=0,
    lossless=True,
)
