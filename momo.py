from PIL import Image
import io, struct, subprocess, ctypes as C
from pathlib import Path

root = Path("MomoNeko")
out = root / "cursors"
out.mkdir(parents=True, exist_ok=True)
(root / "index.theme").write_text(
    "[Icon Theme]\nName=MomoNeko · 桃桃与橘子\nComment=A pink-haired girl and her orange cat\nInherits=breeze_cursors,Adwaita\n"
)
lib = C.CDLL("libXcursor.so.1")
lib.XcursorFilenameLoadImages.restype = C.c_void_p
pack = lambda *a: struct.pack("<" + "I" * len(a), *a)
sizes = [24, 30, 32, 36, 40, 48, 60, 64, 96]
sheet = Image.new("RGB", (720, 240))
for i in range(12):
    sheet.paste(
        "#fff6ed" if i < 6 else "#243746",
        ((i % 6) * 120, i // 6 * 120, (i % 6 + 1) * 120, i // 6 * 120 + 120),
    )
from base64 import b64encode

poses = [b64encode(Path(f"poses/{i}.png").read_bytes()).decode() for i in range(9)]


def render(f, n):
    k, b, y = f
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{n * 3}" height="{n * 3}" viewBox="0 0 64 64" stroke-linejoin="round" stroke-linecap="round"><image x="15" y="{y}" width="49" height="49" xlink:href="data:image/png;base64,{poses[k]}"/>{b}</svg>'''
    return Image.open(
        io.BytesIO(subprocess.check_output(["rsvg-convert"], input=svg.encode()))
    ).resize((n, n), Image.Resampling.LANCZOS)


def make(names, b, h=(32, 32)):
    name, *aliases = names.split()
    frames = b if isinstance(b, list) else [b]
    chunks = []
    toc = []
    pos = 16 + 12 * len(sizes) * len(frames)
    for n in sizes:
        for j, f in enumerate(frames):
            im = render(f, n)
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


small = Image.new("RGB", (360, 60), "#ffefe7")
preview = "default context-menu text help grabbing not-allowed wait progress move ew-resize zoom-in grab".split()


def mark(d, c="#12bace", fill=False):
    return "".join(
        f'<path d="{d}" fill="{c if fill else "none"}" stroke="{col}" stroke-width="{w}"/>'
        for col, w in [("#53304c", 7), ("white", 5.5), (c, 1 if fill else 2.8)]
    )


pink = "#f64876"
a = mark("M4 4L26 14L16 16L13 27Z", pink, True)


def add(names, k, b, h=(15, 15)):
    make(names, (k, b, 15), h)


add("default left_ptr arrow top_left_arrow", 0, a, (3, 3))
add(
    "pointer hand1 hand2 pointing_hand",
    1,
    mark(
        "M10 17V6Q13 1 15 6V12Q17 10 19 13Q22 12 24 16L22 25H12L5 16Q5 12 10 17Z",
        "#08adbf",
        True,
    ),
    (12, 4),
)
for i, name in enumerate(["text xterm", "vertical-text"]):
    add(
        name,
        2,
        f'<g transform="rotate({90 * i} 15 15)">'
        + mark("M9 4H21M15 4V26M9 26H21")
        + "</g>",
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
    mark(
        "M6 17V12Q6 9 10 10V8Q12 5 15 8Q18 6 20 10Q24 9 24 14L22 23H11L5 17Q4 14 12 15L15 17Z",
        pink,
        True,
    )
    + '<path d="M10 10V13M15 8V12M20 10V13M6 16L12 15L15 17" fill="none" stroke="white" stroke-width="1.6"/>',
)
for i in range(2):
    add(
        ["zoom-in", "zoom-out"][i],
        4,
        mark(
            "M21 13A8 8 0 1 1 20.99 12.9M19 19L26 26M10 13H16"
            + ("" if i else "M13 10V16")
        ),
        (13, 13),
    )
add(
    "not-allowed no-drop forbidden crossed_circle X_cursor dnd-none",
    5,
    mark("M25 15A10 10 0 1 1 24.99 14.9M8 8L22 22", pink),
)
for names, k, d in [
    ("copy dnd-copy", 6, "M6 15H24M15 6V24"),
    ("alias dnd-link", 1, "M5 24Q5 11 24 11M17 5L24 11L17 18"),
    ("help question_arrow dnd-ask", 4, "M8 10C8 1 23 1 22 10Q22 13 15 17V18M15 24V25"),
    ("context-menu", 5, "M10 3L12 11L4 9M23 7L17 12L24 16M7 21L14 17L15 24"),
]:
    add(
        names,
        k,
        a
        + '<g transform="translate(24 -1) scale(.75)">'
        + mark(d, pink if k == 5 else "#12bace")
        + "</g>",
        (3, 3),
    )
for i, name in enumerate(["wait watch", "progress left_ptr_watch half-busy"]):
    frames = []
    for j in range(12):
        ring = (
            f'<g transform="rotate({30 * j} 15 15)">'
            + mark("M24 15A9 9 0 1 1 15 6")
            + "</g>"
        )
        frames.append(
            (
                8 if i else 3,
                a + '<g transform="translate(24 0) scale(.75)">' + ring + "</g>"
                if i
                else ring,
                15 - abs(6 - j) / 3,
            )
        )
    make(name, frames, (3, 3) if i else (15, 15))
sheet.save("momo.png")
small.save("momo30.png")
