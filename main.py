#!/usr/bin/env python3
"""THE QUIET TILL - a cash-register shopfront. Pure stdlib rasterizer + PNG."""
import zlib, struct, math, os, random

W = H = 1024
px = bytearray(W * H * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

def setp(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(col)

def blend(x, y, col, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i+k] = int(px[i+k] * (1-a) + col[k] * a)

def rect(x0, y0, x1, y1, col):
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(W-1, int(x1)), min(H-1, int(y1))
    row = bytes(col) * (x1 - x0 + 1)
    for y in range(y0, y1+1):
        i = (y * W + x0) * 3
        px[i:i+len(row)] = row

def rrect(x0, y0, x1, y1, r, col):
    rect(x0+r, y0, x1-r, y1, col)
    rect(x0, y0+r, x1, y1-r, col)
    for cx, cy in ((x0+r, y0+r), (x1-r, y0+r), (x0+r, y1-r), (x1-r, y1-r)):
        circle(cx, cy, r, col)

def circle(cx, cy, r, col):
    for y in range(int(cy-r), int(cy+r)+1):
        dx = math.sqrt(max(0, r*r - (y-cy)**2))
        rect(cx-dx, y, cx+dx, y, col)

def ellipse(cx, cy, rx, ry, col, a=None):
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = 1 - ((y-cy)/ry)**2
        if t < 0: continue
        dx = rx * math.sqrt(t)
        if a is None:
            rect(cx-dx, y, cx+dx, y, col)
        else:
            for x in range(int(cx-dx), int(cx+dx)+1):
                blend(x, y, col, a)

def poly(pts, col):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            rect(nodes[i], y, nodes[i+1], y, col)

def line(x0, y0, x1, y1, w, col):
    steps = max(2, int(math.hypot(x1-x0, y1-y0)) + 1)
    for s in range(steps+1):
        t = s / steps
        circle(x0 + (x1-x0)*t, y0 + (y1-y0)*t, w/2, col)

def outline_rrect(x0, y0, x1, y1, r, w, col):
    rrect(x0, y0, x1, y1, r, col)

# ---- 5x7 bitmap font ----
FONT = {
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'B':["11110","10001","10001","11110","10001","10001","11110"],
 'C':["01110","10001","10000","10000","10000","10001","01110"],
 'D':["11100","10010","10001","10001","10001","10010","11100"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'F':["11111","10000","10000","11110","10000","10000","10000"],
 'G':["01110","10001","10000","10111","10001","10001","01111"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["01110","00100","00100","00100","00100","00100","01110"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'Q':["01110","10001","10001","10001","10101","10010","01101"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'U':["10001","10001","10001","10001","10001","10001","01110"],
 'V':["10001","10001","10001","10001","10001","01010","00100"],
 'W':["10001","10001","10001","10101","10101","10101","01010"],
 'Y':["10001","10001","01010","00100","00100","00100","00100"],
 '0':["01110","10001","10011","10101","11001","10001","01110"],
 '1':["00100","01100","00100","00100","00100","00100","01110"],
 '2':["01110","10001","00001","00110","01000","10000","11111"],
 '3':["11111","00010","00100","00010","00001","10001","01110"],
 '4':["00010","00110","01010","10010","11111","00010","00010"],
 '5':["11111","10000","11110","00001","00001","10001","01110"],
 '6':["00110","01000","10000","11110","10001","10001","01110"],
 '7':["11111","00001","00010","00100","01000","01000","01000"],
 '8':["01110","10001","10001","01110","10001","10001","01110"],
 '9':["01110","10001","10001","01111","00001","00010","01100"],
 '$':["00100","01111","10100","01110","00101","11110","00100"],
 '.':["00000","00000","00000","00000","00000","01100","01100"],
 ':':["00000","01100","01100","00000","01100","01100","00000"],
 '-':["00000","00000","00000","11111","00000","00000","00000"],
 '+':["00000","00100","00100","11111","00100","00100","00000"],
 '=':["00000","00000","11111","00000","11111","00000","00000"],
 '%':["11001","11010","00010","00100","01000","01011","10011"],
 '!':["00100","00100","00100","00100","00100","00000","00100"],
 ' ':["00000"]*7,
}
def text_w(s, scale, spacing=None):
    sp = scale if spacing is None else spacing
    return len(s) * (5*scale + sp) - sp

def text(s, cx, y, scale, col, spacing=None):
    sp = scale if spacing is None else spacing
    x = cx - text_w(s, scale, sp)//2
    for ch in s.upper():
        g = FONT.get(ch, FONT[' '])
        for ry, row in enumerate(g):
            for rx, bit in enumerate(row):
                if bit == '1':
                    rect(x+rx*scale, y+ry*scale, x+(rx+1)*scale-1, y+(ry+1)*scale-1, col)
        x += 5*scale + sp
    return x

# ---- palette ----
NAVY = C("101E3C"); NAVY2 = C("1B3A5C"); TEAL = C("0E7C7B"); TEALD = C("0A5A5E")
CORAL = C("E4572E"); CORALD = C("B93E1E"); CREAM = C("FFF3D6"); MUSTARD = C("F2B705")
INK = C("17233B"); WHITE = C("FFFFFF"); PAPER = C("FFF8E7"); GLOW = C("8CF5C3")
PINK = C("F2789F"); SKYBLUE = C("5BC0EB"); LILAC = C("9B7EDE")

# ---- night sky gradient ----
for y in range(H):
    t = y / H
    col = tuple(int(NAVY[i]*(1-t) + NAVY2[i]*t) for i in range(3)) if y < 860 else NAVY
    rect(0, y, W-1, y, col)
random.seed(9)
for _ in range(150):
    x, y = random.randrange(W), random.randrange(0, 620)
    r = random.choice([1, 1, 2, 2, 3])
    circle(x, y, r, C("DCE9FF") if random.random() < .7 else MUSTARD)
# crescent moon top-left
circle(96, 92, 42, C("FFE9A8"))
circle(118, 80, 38, NAVY)

# (single building only - no neighbouring houses)

# ---- sidewalk ----
rect(0, 860, W-1, H-1, C("8D99AE"))
rect(0, 860, W-1, 878, C("B8C2D4"))
rect(0, 992, W-1, H-1, C("5B6B82"))
for x in range(0, W+1, 170):
    line(x, 880, x-46, 992, 4, C("6E7D94"))
line(0, 936, W, 936, 4, C("6E7D94"))
# warm pool of light on pavement
ellipse(512, 918, 360, 52, C("FFD166"), a=0.28)
ellipse(512, 912, 240, 34, C("FFE9A8"), a=0.25)

# building shadow
ellipse(512, 872, 370, 26, C("22304D"), a=0.55)

# ---- receipt paper curling out of the top (behind sign) ----
# wavy strip
pts_l, pts_r = [], []
for i in range(21):
    t = i/20
    y = 36 + t*190
    sway = math.sin(t*5.2)*16
    pts_l.append((648+sway, y)); pts_r.append((812+sway, y))
poly(pts_l + pts_r[::-1], PAPER)
# serrated top edge
for i in range(8):
    poly([(648+i*21, 38),(659+i*21, 20),(670+i*21, 38)], PAPER)
# printed lines on receipt
for i, wd in enumerate([120, 92, 128, 70, 108]):
    y = 62 + i*30
    sway = math.sin(((y-36)/190)*5.2)*16
    rect(672+sway, y, 672+sway+wd, y+9, C("9AA5B5"))
# (receipt lines only; the amount lives on the display window)

# ---- register body ----
# main body coral with side shading
rrect(196, 300, 828, 862, 26, CORAL)
rect(760, 320, 828, 862, CORALD)
rrect(196, 300, 828, 862, 26, CORAL)  # reset, shade drawn below as strip
rect(786, 330, 814, 848, CORALD)
rect(210, 330, 228, 848, C("F07A4E"))
# base plinth / drawer counter band
rrect(176, 792, 848, 866, 14, TEALD)
rect(176, 792, 848, 808, TEAL)
# drawer handle + coin slots on plinth (sides of door)
rrect(252, 824, 392, 840, 8, MUSTARD)
rrect(632, 824, 772, 840, 8, MUSTARD)
for cx in (286, 322, 358, 666, 702, 738):
    circle(cx, 832, 5, INK)

# ---- sign board ----
rrect(128, 168, 896, 292, 22, INK)
rrect(140, 180, 884, 280, 16, MUSTARD)
# bulbs around sign
for x in range(168, 880, 56):
    circle(x, 190, 6, C("FFF0B3")); circle(x, 272, 6, C("FFF0B3"))
text("THE QUIET TILL", 512, 202, 8, INK, spacing=9)

# ---- receipt-paper awning under sign ----
poly([(206,318),(818,318),(852,392),(172,392)], PAPER)
for i in range(9):  # scalloped edge
    circle(210+i*76, 392, 38, PAPER)
rect(206, 318, 818, 330, C("E8DCC2"))
# printed ledger lines on awning
for i, (x0, wd) in enumerate([(238,96),(238,70),(238,110)]):
    rect(x0, 342+i*16, x0+wd, 342+i*16+7, C("B7C0CE"))
for i, (x0, wd) in enumerate([(690,96),(716,70),(676,110)]):
    rect(x0, 342+i*16, x0+wd, 342+i*16+7, C("B7C0CE"))
text("NIGHT LEDGER", 512, 340, 4, TEALD, spacing=5)

# ---- amount display window ----
rrect(282, 436, 742, 548, 18, INK)
rrect(296, 450, 728, 534, 12, C("0B2E2A"))
text("$128.40", 512, 464, 7, GLOW, spacing=8)
text("CASH IN DRAWER", 512, 518, 2, C("5FA88A"), spacing=4)
# (display sits flush on the register body)

# ---- keypad windows flanking the door ----
key_cols = [MUSTARD, SKYBLUE, PINK, GLOW, LILAC, CREAM, SKYBLUE, MUSTARD, PINK]
symbols = ["7","8","9","4","5","6","1","2","3"]
for side, gx in enumerate((232, 628)):
    for r in range(3):
        for cidx in range(3):
            k = r*3+cidx
            x = gx + cidx*62; y = 584 + r*62
            rrect(x, y, x+52, y+52, 10, INK)
            rrect(x+4, y+4, x+48, y+48, 8, key_cols[k] if side == 0 else key_cols[(k+4) % 9])
            text(symbols[k], x+26, y+12, 4, INK, spacing=0)
# equals key strip under left pad / plus under right
rrect(232, 770, 408, 794, 8, TEAL); text("=", 320, 774, 3, WHITE, spacing=0)
rrect(628, 770, 804, 794, 8, TEAL); text("+", 716, 774, 3, WHITE, spacing=0)

# ---- central door ----
rrect(448, 566, 576, 864, 16, INK)
rrect(460, 578, 564, 864, 12, TEAL)
rrect(476, 596, 548, 700, 10, C("BFEFF2"))       # door glass
line(486, 690, 532, 606, 9, WHITE)               # glass shine
rrect(476, 596, 548, 700, 10, C("BFEFF2"))
line(488, 688, 530, 610, 8, WHITE)
# OPEN sign hanging in glass
rrect(484, 626, 540, 656, 6, CORAL)
text("OPEN", 512, 634, 2, WHITE, spacing=3)
line(492, 626, 512, 600, 3, INK); line(532, 626, 512, 600, 3, INK)
# door panels + knob
rrect(478, 720, 546, 782, 8, TEALD)
circle(548, 742, 9, MUSTARD); circle(548, 742, 4, INK)
rect(460, 842, 564, 864, TEALD)
# step
poly([(436,864),(588,864),(606,888),(418,888)], C("6E7D94"))
rect(418, 880, 606, 888, C("93A3BB"))

# ---- big number 9 plaque beside the door ----
# On the wall pillar between door (ends x=576) and right keypad (starts x=628):
# a tall cream plaque so the 9 stays large without covering any key window.
rrect(578, 558, 626, 666, 10, INK)
rrect(584, 564, 620, 660, 7, CREAM)
text("9", 602, 580, 6, CORALD, spacing=0)
circle(602, 640, 5, MUSTARD)

# ---- side cards: what we sell (card-fee % left, three leaks right) ----
rrect(224, 436, 272, 548, 8, INK)
rrect(230, 442, 266, 542, 6, CREAM)
text("%", 248, 462, 5, CORALD, spacing=0)
text("FEE", 248, 508, 2, TEALD, spacing=2)
rrect(752, 436, 800, 548, 8, INK)
rrect(758, 442, 794, 542, 6, CREAM)
text("3", 776, 456, 5, CORALD, spacing=0)
for i, xx in enumerate((764, 776, 788)):  # three leak drops
    circle(xx, 516, 5, SKYBLUE)
    poly([(xx-5, 514), (xx+5, 514), (xx, 500)], SKYBLUE)

# ---- street lamp (left) ----
for ang in range(0, 360, 45):  # lamp rays instead of a grey halo disc
    dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    if dy < 0.4:
        line(142+dx*30, 542+dy*30, 142+dx*44, 542+dy*44, 5, C("FFD166"))
line(92, 884, 92, 560, 12, INK)
line(92, 560, 134, 538, 10, INK)
circle(142, 542, 21, C("FFF6D8"))
poly([(114,526),(170,526),(156,500),(128,500)], TEALD)
rect(72, 872, 112, 890, INK)
# small plant pot right of door
poly([(856,884),(912,884),(902,836),(866,836)], CORALD)
for dx, dy in [(-16,-34),(0,-48),(16,-34),(-8,-24),(10,-22)]:
    line(884, 840, 884+dx, 840+dy, 7, TEAL)
    circle(884+dx, 840+dy, 10, C("2FA36B"))
# coin stack on sidewalk left
for i in range(4):
    ellipse(300, 908-i*13, 34, 10, MUSTARD)
    ellipse(300, 904-i*13, 34, 10, C("FFD166"))
# (plain coin stack, no label)

# ---- write PNG ----
def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    # Validate the encoded bytes before touching the filesystem, so a
    # corrupt image is caught here rather than silently written out.
    if not png.startswith(b"\x89PNG\r\n\x1a\n") or b"IEND" not in png[-12:]:
        raise ValueError("encoded PNG failed signature/IEND validation")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# Output location: the make.fun sandbox mounts the repo read-only at /bot
# and provides a writable output directory (MAKEFUN_OUTPUT_DIR, normally
# /output), so write there first. Only fall back to a local entry.png
# (script directory, then cwd) when no output directory is available or
# writing to it fails. A failed write must never crash the run: in the
# sandbox the repo directory is read-only, and an uncaught
# PermissionError there previously exited 1 before /output was written.
here = os.path.dirname(os.path.abspath(__file__))
output_dirs = []
env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
if env_dir:
    output_dirs.append(env_dir)
if os.path.isdir("/output") and "/output" not in output_dirs:
    output_dirs.append("/output")

written = None
for out_dir in output_dirs:
    try:
        n = write_png(os.path.join(out_dir, "entry.png"))
    except OSError as exc:
        print(f"warning: could not write {out_dir}/entry.png: {exc}")
        continue
    written = os.path.join(out_dir, "entry.png")
    print(f"{written} {W}x{H} {n} bytes")
    break

if written is None:
    for local_path in (os.path.join(here, "entry.png"),
                       os.path.join(os.getcwd(), "entry.png")):
        try:
            n = write_png(local_path)
        except OSError as exc:
            print(f"warning: could not write {local_path}: {exc}")
            continue
        written = local_path
        print(f"{written} {W}x{H} {n} bytes")
        break

if written is None:
    print("warning: entry.png could not be written anywhere")
