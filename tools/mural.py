"""Rebuild the Fab Lab wall mural from the photos in mural/ for the walkthrough.

Run: uv run --with opencv-python-headless --with numpy tools/mural.py
Writes site/mural/art.jpg (cut-out pieces), paint.webp (what is painted on the wall) and
pieces.js (piece outlines, extruded by site/app.js). Uses macOS sips to read the HEIC photos.

IMG_6773 has true daylight colour but a table saw in the way; IMG_5150 shows the whole mural under
a lamp. Both are straightened to the wall plane, IMG_5150 is colour matched to IMG_6773, and the
pieces are cut out by colour, with hand-traced outlines where white art meets the white wall.
Outline coordinates are on a 1300-unit-wide view of the wall; K scales them to pixels.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "mural"
W, H = 3000, 2521                      # wall proportions 1.19, from the photo geometry
K = W / 1300
# Wall corners in IMG_6773 at 1400 px wide: top left, top right (out of frame), bottom right, bottom left
CORNERS = np.float32([(461, 68.5), (1277, -250), (1160, 699), (476, 574)])


def poly(*pts):
    return (np.array(pts, float) * K).round().astype(np.int32)


def mask(*polys):
    m = np.zeros((H, W), np.uint8)
    for p in polys:
        cv2.fillPoly(m, [p], 255)
    return m


# ---------- straighten ----------
def load(name, tmp):
    jpg = Path(tmp) / f"{name}.jpg"
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "95",
                    str(ROOT / "mural" / f"{name}.HEIC"), "--out", str(jpg)], check=True, capture_output=True)
    return cv2.imread(str(jpg))


def match(a, b):
    """Homography from photo a to photo b, both at 2000 px wide."""
    sift, k = cv2.SIFT_create(8000), []
    for im in (a, b):
        s = 2000 / im.shape[1]
        k.append(sift.detectAndCompute(cv2.cvtColor(cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), None))
    good = [m for m, n in cv2.BFMatcher().knnMatch(k[0][1], k[1][1], k=2) if m.distance < .72 * n.distance]
    p, q = (np.float32([k[i][0][m.queryIdx if i == 0 else m.trainIdx].pt for m in good]) for i in (0, 1))
    return cv2.findHomography(p, q, cv2.RANSAC, 4)[0]


def straighten(im, h):
    s = im.shape[1] / 1400
    m = np.diag([s, s, 1.]) @ h @ np.diag([1 / W, 1 / H, 1.])
    return cv2.warpPerspective(im, np.linalg.inv(m), (W, H), flags=cv2.INTER_AREA).astype(np.float32)


# ---------- light and colour ----------
def even_light(im, first, bad=None):
    """Divide by the light falling on the bare wall, so white paint becomes 1.0 everywhere."""
    f = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    valid = f.sum(2) > 25
    if bad is not None:
        valid &= cv2.resize(bad, (W // 4, H // 4)) == 0
    field = np.ones_like(f) * np.float32(first)
    for sigma, lo, hi, sat in ((160, .55, 1.6, .16), (90, .72, 1.35, .13), (50, .84, 1.2, .10), (35, .88, 1.15, .08)):
        q = f / field
        mx, mn = q.max(2), q.min(2)
        m = (valid & ((mx - mn) / np.maximum(mx, .01) < sat) & (mx > lo) & (mx < hi)).astype(np.uint8)
        m = cv2.erode(m, np.ones((5, 5))).astype(np.float32)
        blur = lambda x: cv2.GaussianBlur(x, (0, 0), sigma) + 1e-4 * cv2.GaussianBlur(x, (0, 0), sigma * 4)
        field = blur(f * m[..., None]) / (blur(m) + 1e-9)[..., None]
    return im / np.maximum(cv2.resize(field, (W, H)), 8)


def terms(x):
    b, g, r = x[..., [0]], x[..., [1]], x[..., [2]]
    return np.concatenate([x, x ** 2, b * g, g * r, b * r, np.ones_like(b)], -1)


def flat_wall():
    with tempfile.TemporaryDirectory() as tmp:
        day, lamp = load("IMG_6773", tmp), load("IMG_5150", tmp)
    d = np.diag([2000 / 1400] * 2 + [1.])
    h_day = cv2.getPerspectiveTransform(np.float32([(0, 0), (1, 0), (1, 1), (0, 1)]), CORNERS)
    h_lamp = np.linalg.inv(d) @ np.linalg.inv(match(lamp, day)) @ d @ h_day
    chair = mask(poly((0, 780), (215, 782), (238, 830), (225, 880), (195, 950), (130, 985), (130, 1101), (0, 1101)),
                 poly((0, 420), (45, 420), (50, 600), (0, 610)))
    day = even_light(straighten(day, h_day), (200, 215, 220))
    lamp = even_light(straighten(lamp, h_lamp), (165, 180, 195), chair)
    # learn lamp colour -> daylight colour where both photos see the art, rare colours weighted up
    seen = mask(poly((80, 100), (460, 100), (1200, 330), (1200, 900), (730, 900), (715, 835), (560, 835), (380, 800), (260, 800), (80, 600)))
    pick = np.zeros_like(seen)
    pick[::5, ::5] = 1
    pick = (pick > 0) & (seen > 0)
    a, b = (cv2.GaussianBlur(x, (0, 0), 3)[pick] for x in (lamp, day))
    _, inv, n = np.unique((a.clip(0, 1.29) * 8).astype(int) @ [1, 20, 400], return_inverse=True, return_counts=True)
    wt = 1 / np.sqrt(n[inv] * np.maximum(1, n[inv] / 400))
    ok = (a.max(1) < 1.3) & (b.max(1) < 1.3)
    for _ in range(2):
        x = np.linalg.lstsq(terms(a[ok]) * wt[ok, None], b[ok] * wt[ok, None], rcond=None)[0]
        ok &= np.abs(terms(a) @ x - b).max(1) < .2
    out = np.clip(terms(lamp.clip(0, 1.4)) @ x, 0, 1.02)
    m = mask(poly((0, 0), (350, 0), (350, 705), (418, 712), (418, 790), (386, 806), (386, 822), (0, 822))) / np.float32(255)
    m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    return ((out * (1 - m) + day.clip(0, 1.02) * m) * 245).clip(0, 255).astype(np.uint8)


# ---------- hand-traced outlines ----------
FOX = poly((312, 767), (320, 758), (323, 748), (327, 733), (331, 722), (334, 720), (338, 723), (345, 732), (350, 741), (381, 740), (386, 730), (391, 722), (396, 719.5), (400, 722), (403, 735), (404, 750), (409, 757), (412, 766), (415.5, 768), (413, 777), (409, 787), (403, 795), (396, 801), (389.5, 805), (391, 814), (393, 824), (394, 840), (395, 858), (393.5, 867), (389.5, 866), (385, 860), (379.5, 850), (357, 851), (353, 861), (348, 870), (344, 871), (341, 865), (339, 855), (337.5, 848), (310, 850), (285, 850), (281, 861), (275, 870), (271, 870), (269, 864), (269, 850), (270, 820), (273, 809), (262, 810), (250, 807), (242, 800), (236, 790), (232, 783), (232, 773), (233, 763), (245, 767), (256, 768), (268, 766), (277, 770), (283, 776), (286, 786), (286, 800), (300, 796), (322, 791), (317, 783), (312, 772))
DOG = poly((521, 727), (526, 719), (534, 714), (540, 713), (546, 716), (552, 713), (560, 711), (564, 711), (565, 706), (568, 709), (571, 705), (574, 707), (577, 711), (585, 712), (593, 715), (599, 720), (606, 718), (612, 718), (619, 722), (625, 730), (628, 738), (634, 745), (637, 752), (637, 761), (634, 769), (629, 773), (622, 773), (616, 770), (610, 774), (609, 777), (606, 779), (613, 784), (621, 790), (629, 796), (636, 801), (638, 795), (641, 790), (650, 785), (658, 781), (662, 778), (666, 776), (669, 779), (668, 785), (668, 790), (664, 796), (659, 799), (658, 803), (652, 807), (642, 810), (643, 820), (643, 832), (640, 842), (635, 847), (630, 848), (629, 843), (627, 839), (623, 835), (600, 836), (580, 837.5), (577, 844), (572, 849), (567, 850), (565, 845), (564, 835), (549, 834), (545, 841), (540, 845), (535, 846), (532, 843), (531, 835), (531, 810), (533, 795), (538, 781), (533, 777), (527, 771), (522, 772.5), (515, 771), (511, 764), (511, 757), (510, 748), (511, 740), (515, 733))
TAIL_TIP = poly((1107, 725), (1113, 716), (1122, 708), (1133, 703), (1148, 701.5), (1150, 703), (1146, 711), (1148, 717), (1156, 725), (1163, 733), (1167, 742), (1150, 750), (1125, 750), (1108, 738))
BIRD1 = poly((575, 510), (578, 505), (583, 504.5), (586, 506), (586.5, 513), (585.5, 520), (586, 526), (592, 527), (598, 531), (603, 538), (607, 543.5), (614, 548), (609, 551), (605, 553), (601, 559), (598, 570), (594, 582), (590, 592), (583, 602), (573, 608), (565, 611), (567, 620), (563, 621), (559, 612), (549, 613), (549, 622.5), (545, 622), (543, 613), (525, 611.5), (517, 620), (507, 631), (499, 639), (494, 640), (490, 637), (484, 636.5), (481, 634), (482, 628), (487, 619), (497, 610), (502, 605), (506, 597), (512, 587), (520, 575), (532, 565), (545, 556), (553, 550), (559, 542), (564, 534), (570, 529), (577, 526), (580, 525), (576, 518))
BIRD2 = poly((740, 446), (745, 444), (750, 446), (752, 452), (750, 459), (745, 465), (752, 466), (758, 470), (763, 478), (768, 487), (775, 493), (788, 501), (800, 512), (809, 525), (813, 535), (815, 544), (824, 553), (833, 563), (838, 573), (839, 578), (836, 581), (830, 580), (828, 583), (823, 583), (818, 581), (812, 574), (804, 563), (797, 554), (780, 555), (779, 563), (775, 564), (773, 555), (763, 554), (761, 562), (758, 560), (759, 553), (750, 550), (745, 547), (738, 540), (733, 530), (730, 519), (727, 505), (722, 495), (717, 491), (710, 488), (717, 484), (721, 477), (727, 469), (734, 466), (740, 465.5), (740, 455))
PENCIL = poly((414, 795), (419, 794), (427, 794.5), (436, 797), (445, 800), (470, 817), (495, 835), (508, 846), (517, 853), (521, 857), (521, 862), (517, 869), (511, 875), (506, 876), (497, 871), (490, 866), (470, 851), (450, 835), (432, 821), (424, 812), (417, 804))
RIBBON = poly((697, 537), (703, 533), (706, 522), (706, 507), (708, 497), (714, 494), (719, 498), (721, 510), (722, 530), (722, 555), (723, 575), (727, 598), (733, 612), (738, 618))
THREADS = (poly((603, 578), (606, 573), (607, 560), (610, 552), (614, 551.5), (618, 558), (618, 568), (613, 580), (607, 592), (606, 605), (609, 612)),
           poly((638, 640), (644, 645), (647, 652), (647, 662), (650, 667), (655, 669.5)))
SKY_LEFT = poly((246, 822), (252, 815), (262, 811), (275, 811), (290, 830), (352, 845), (352, 882), (335, 882), (320, 885), (300, 889), (280, 884), (260, 878), (246, 875), (238, 864), (236, 850), (240, 835))   # a chair hides its left end
BEHIND_WRENCH = poly((1012, 780), (1083, 787), (1098, 800), (1098, 825), (1010, 820))


def strip(width, *lines):
    m = np.zeros((H, W), np.uint8)
    cv2.polylines(m, lines, False, 255, round(width * K))
    return m


def lettering(photo):
    """sf-logo.svg drawn where the painted logo sits in the photo (photo = dark pixels there)."""
    loops = []
    for path in re.findall(r' d="([^"]+)"', (ROOT / "sf-logo.svg").read_text()):
        group = []
        for cmd, args in re.findall(r"([MLCZ])([^MLCZ]*)", path):
            v = np.array([float(n) for n in re.findall(r"-?[\d.]+", args)]).reshape(-1, 2)
            if cmd == "M":
                group.append([v[0]])
            elif cmd == "L":
                group[-1].extend(v)
            elif cmd == "C":
                for a, b, c in v.reshape(-1, 3, 2):
                    p, t = group[-1][-1], np.linspace(0, 1, 13)[1:, None]
                    group[-1].extend((1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t ** 2 * b + t ** 3 * c)
        loops.append([np.array(g) for g in group])
    pts = np.concatenate([g for group in loops for g in group])
    ys, xs = np.nonzero(tidy(photo, 3, 3) > 128)
    lo, hi = np.array([xs.min(), ys.min()]), np.array([xs.max(), ys.max()])
    scale = (hi - lo) / (pts.max(0) - pts.min(0))
    print("logo scale x/y agreement: %.3f" % (scale[0] / scale[1]))
    out = np.zeros((H, W), np.uint8)
    for group in loops:                                             # even-odd fill keeps the letters' holes open
        one = np.zeros((H, W), np.uint8)
        cv2.fillPoly(one, [(((g - pts.min(0)) * scale + lo) * 16).round().astype(np.int32) for g in group], 255, cv2.LINE_AA, 4)
        out = np.maximum(out, one)
    a, b = out > 128, photo > 128
    print("logo overlap with photo: %.3f" % ((a & b).sum() / (a | b).sum()))
    return out


def repaint_corner(art):
    """The chair's shadow falls on the lower left: put back the flat colours seen elsewhere."""
    med = lambda x0, y0, x1, y1: np.median(art[int(y0 * K):int(y1 * K), int(x0 * K):int(x1 * K)].reshape(-1, 3), 0)
    orange, sky = med(300, 803, 330, 815), med(445, 765, 460, 790)
    low = np.arange(H)[:, None] > 816 * K
    fox = mask(FOX) > 0
    red = cv2.GaussianBlur(art, (0, 0), 1.5).astype(float)
    red = red[..., 2] > red[..., 0] * 1.18
    art[(mask(SKY_LEFT) > 0) & ~fox] = sky
    art[fox & low & red] = orange
    art[fox & low & ~red] = (243, 246, 248)
    return art


def box(m, x0, y0, x1, y1):
    out = np.zeros_like(m)
    s = np.s_[int(y0 * K):int(y1 * K), int(x0 * K):int(x1 * K)]
    out[s] = m[s]
    return out


def tidy(m, close=9, open_=9):
    e = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
    return cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, e(close)), cv2.MORPH_OPEN, e(open_))


def outlines(m, holes=False, min_area=900):
    cs, tree = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    res = []
    for i, c in enumerate(cs):
        if tree[0][i][3] >= 0 or cv2.contourArea(c) < min_area:
            continue
        inner = [h for j, h in enumerate(cs) if tree[0][j][3] == i and cv2.contourArea(h) > 2500] if holes else []
        res.append((c, inner))
    return res


def smooth(c, sigma=2.5):
    p = c[:, 0, :].astype(np.float64)
    r = int(sigma * 4)
    g = np.exp(-np.arange(-r, r + 1) ** 2 / 2 / sigma ** 2)
    g /= g.sum()
    q = np.stack([np.convolve(np.concatenate([p[-r:, i], p[:, i], p[:r, i]]), g, "valid") for i in (0, 1)], 1)
    return cv2.approxPolyDP(q.astype(np.float32)[:, None], .9, True)[:, 0]


def main():
    cache = Path(sys.argv[1]) if len(sys.argv) > 1 else None       # optional: reuse the straightened wall
    if cache and cache.exists():
        art = cv2.imread(str(cache))
    else:
        art = flat_wall()
        if cache:
            cv2.imwrite(str(cache), art)
    art = repaint_corner(art)
    lab = cv2.cvtColor(cv2.bilateralFilter(art, 9, 30, 5), cv2.COLOR_BGR2LAB).astype(int)
    L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    chroma = np.hypot(a, b)
    to = lambda m: m.astype(np.uint8) * 255
    green = to((a < -9) & (chroma > 13) & (b > -a * -.35 - 8))
    orange = to((a > 30) & (b > 22) & (L < 175))
    blue = to((b < -28) & (L < 165))
    ribbon, yarn = strip(6, RIBBON), strip(4.2, *THREADS)
    cv2.ellipse(yarn, tuple(int(v * K) for v in (625.5, 622)), tuple(int(v * K) for v in (20.5, 21)), 0, 0, 360, 255, -1)

    leaves = tidy(box(green, 80, 115, 1235, 803))
    leaves |= tidy(box(green, 1145, 700, 1195, 800), 5, 5)
    fat = lambda m: cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    leaves |= box(fat(ribbon), 700, 556, 760, 625) | box(fat(strip(4.2, THREADS[0])), 600, 556, 625, 612) | box(yarn, 600, 600, 640, 640)
    leaves[:int(312 * K), :int(610 * K)] = 0                       # the lettering is green too
    leaves = tidy(leaves)
    sun = tidy(box(to(b > 35), 525, 305, 710, 490))
    squirrel = tidy(box(orange, 985, 680, 1175, 865)) | mask(TAIL_TIP, BEHIND_WRENCH)
    wrench = tidy(box(blue, 965, 780, 1096, 830), 5, 5)
    scissors = tidy(box(blue, 450, 730, 505, 806), 5, 3)
    sign = tidy(box(to((b > 8) | (L < 170)), 1090, 893, 1175, 945), 15, 9)

    pieces = []
    for m, layer, holes in ((leaves, 1, False), (sun, 1, True), (squirrel, 1, False), (mask(FOX), 1, False), (mask(DOG), 1, False),
                            (mask(PENCIL), 1, False), (scissors, 1, True), (sign, 1, False), (mask(BIRD1), 2, False), (mask(BIRD2), 2, False), (yarn, 2, False), (ribbon, 2, False), (wrench, 2, True)):
        for c, inner in outlines(m, holes):
            one = np.zeros((H, W), np.uint8)
            cv2.drawContours(one, [c], -1, 255, -1)
            px = art[cv2.erode(one, np.ones((9, 9))) > 0]
            if len(px) < 50:
                continue
            bgr = np.median(px, 0)
            pieces.append(dict(layer=layer, edge="#%02x%02x%02x" % tuple(int(v * .82) for v in bgr[::-1]),
                               outline=(smooth(c) / [W, H]).round(4).ravel().tolist(),
                               holes=[(smooth(h) / [W, H]).round(4).ravel().tolist() for h in inner], _c=c, _i=inner))

    # paint: logo, tree and hills, plus a soft shadow under the cut-outs
    cut = np.zeros((H, W), np.uint8)
    for p in pieces:
        cv2.drawContours(cut, [p["_c"]], -1, 255, -1)
        cv2.drawContours(cut, p["_i"], -1, 0, -1)
    logo = box(((215 - L) / 70 * 255).clip(0, 255).astype(np.uint8), 80, 100, 605, 310)
    logo = lettering(logo)
    ground = mask(poly((238, 800), (420, 745), (500, 742), (640, 755), (820, 780), (930, 800), (820, 290), (1120, 290), (1128, 640), (1100, 760), (1215, 860), (1215, 900), (1085, 890), (1090, 955), (815, 955), (800, 925), (238, 905)))
    tree = ground & to((chroma > 15) | (cut > 0))
    tree = tidy(tree, 21, 25)
    tree[int(795 * K):, :int(347 * K)] = 0
    tree |= mask(SKY_LEFT)
    paint = art.copy()
    paint[:int(312 * K), :int(610 * K)] = (44, 66, 28)
    alpha = cv2.GaussianBlur(np.maximum(cv2.erode(tree, np.ones((3, 3))), logo), (0, 0), 1.1).astype(np.float32) / 255
    drop = cv2.GaussianBlur(np.roll(cut, (9, 8), (0, 1)), (0, 0), 7).astype(np.float32) / 255 * .38
    total = alpha + drop * (1 - alpha)
    rgb = paint * (alpha * (1 - drop * .8) / np.maximum(total, 1e-4))[..., None]

    OUT.mkdir(exist_ok=True)
    size = (2048, round(2048 * H / W))
    small = lambda im: cv2.resize(im, size, interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(OUT / "art.jpg"), small(art), [cv2.IMWRITE_JPEG_QUALITY, 88])
    rgba = np.dstack([rgb.clip(0, 255), total * 255]).astype(np.uint8)
    cv2.imwrite(str(OUT / "paint.webp"), small(rgba), [cv2.IMWRITE_WEBP_QUALITY, 88])
    data = [{k: v for k, v in p.items() if k[0] != "_"} for p in pieces]
    (OUT / "pieces.js").write_text("// Generated by tools/mural.py\nwindow.MURAL=" + json.dumps(data, separators=(",", ":")) + ";\n")
    print(len(pieces), "pieces,", sum(len(p["outline"]) // 2 for p in pieces), "points")

    if cache:                                                       # check image next to the cache
        chk = (rgba[..., :3] * (total[..., None]) + 250 * (1 - total[..., None])).astype(np.uint8)
        chk[cut > 0] = art[cut > 0]
        for p in pieces:
            cv2.polylines(chk, [(np.array(p["outline"]).reshape(-1, 2) * [W, H]).astype(np.int32)], True, (255, 0, 255) if p["layer"] == 1 else (0, 0, 0), 3)
        cv2.imwrite(str(cache.with_name("check.png")), cv2.resize(chk, (1500, round(1500 * H / W)), interpolation=cv2.INTER_AREA))


main()
