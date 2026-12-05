# 姐夫嚴選片尾｜鼓掌版四個模板（A 中央大拍手、B 左右拍手、C 掌聲滿版、D 拍手跳字）
import sys, os, math, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from tanten import LOGO, F, SERIF, text_img, put, putc, gline, ease, clamp, CREAM, COPPER
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, HERE); from hand2 import clap_pair
import soundfile as sf

W, H, FPS, DUR = 1080, 1920, 30, 3.0
P = os.path.join(HERE, "icons") + "/"
GOLDL = (205, 170, 110)

def svg(path, h, color):
    png = subprocess.run(["rsvg-convert", "-h", str(h), path], capture_output=True).stdout
    im = Image.open(__import__("io").BytesIO(png)).convert("RGBA")
    col = Image.new("RGBA", im.size, color + (255,)); col.putalpha(im.getchannel("A")); return col

_cache = {}
def palm(h, fillc=(255, 252, 246)):
    """銅色線條手掌＋實心底（重疊時看得清楚）"""
    if (h, fillc) not in _cache:
        fill = svg(P + "fill/hand-palm-fill.svg", h, fillc)
        line = svg(P + "light/hand-palm-light.svg", h, COPPER)
        im = Image.new("RGBA", fill.size, (0, 0, 0, 0)); im.alpha_composite(fill); im.alpha_composite(line)
        _cache[(h, fillc)] = im
    return _cache[(h, fillc)]

def clap_phase(t, hits, close=0.10, open_=0.16):
    """0＝張開，1＝合掌；每個拍點前 close 秒合起、後 open_ 秒張開"""
    p = 0.0
    for th in hits:
        if th - close <= t < th: p = max(p, ease((t - (th - close)) / close))
        elif th <= t < th + open_: p = max(p, 1 - ease((t - th) / open_))
    return p

def pair(base, cx, cy, h, ph, a=1.0, tilt=0.0, fillc=(255, 252, 246)):
    """一對手掌：以手腕為支點，往中間轉；ph＝合掌程度"""
    im = palm(h, fillc); w = im.width
    ang = 24 - 18 * ph; gap = w * (1.18 - 0.56 * ph)
    for side in (-1, 1):
        hand = im if side == 1 else im.transpose(Image.FLIP_LEFT_RIGHT)
        cv = Image.new("RGBA", (h * 2, h * 2), (0, 0, 0, 0)); cv.alpha_composite(hand, (h - w // 2, h - int(h * 0.92)))
        r = cv.rotate(side * ang + tilt, resample=Image.BICUBIC, center=(h, h))
        put(base, r, cx + side * gap / 2 - h, cy + h * 0.45 - h, a)

def burst(base, cx, cy, h, u, a=1.0):
    """合掌瞬間的放射線＋小星光（logo 裡的 ✦）"""
    if not (0 <= u < 0.32): return
    k = ease(u / 0.32); al = (1 - k) * a
    d = ImageDraw.Draw(base)
    for ang in (-60, -30, 0, 30, 60):
        r0 = h * (0.62 + 0.18 * k); r1 = r0 + h * 0.16
        rad = math.radians(ang - 90)
        x0, y0 = cx + r0 * math.cos(rad), cy + r0 * math.sin(rad); x1, y1 = cx + r1 * math.cos(rad), cy + r1 * math.sin(rad)
        lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line((x0, y0, x1, y1), fill=COPPER + (int(255 * al),), width=max(3, h // 45))
        base.alpha_composite(lay)

def sparkle(base, x, y, s, a, col=None):
    if a <= 0: return
    lay = Image.new("RGBA", (int(s * 2) + 4, int(s * 2) + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = s + 2
    pts = []
    for i in range(8):
        rr = s if i % 2 == 0 else s * 0.28; an = math.pi / 4 * i - math.pi / 2; pts.append((c + rr * math.cos(an), c + rr * math.sin(an)))
    d.polygon(pts, fill=(col or GOLDL) + (int(255 * a),)); put(base, lay, x - c, y - c)

def logo_block(base, u, y, size=420, t0=0.0, a=1.0):
    lg = LOGO.copy(); lg.thumbnail((size * 1.35, size), Image.LANCZOS)
    v = ease((u - t0) / 0.35); s = 0.9 + 0.1 * v
    l2 = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS); put(base, l2, (W - l2.width) // 2, y - l2.height // 2, a * v)

TXT = text_img([("姐夫嚴選為您挑選", COPPER)], F(SERIF, 54), stroke=0, glow=1, shadow=0.0)
def tagline(base, u, y, t0):
    v = ease((u - t0) / 0.45); putc(base, TXT, y, v)
    L = int(170 * ease((u - t0 - 0.15) / 0.6))
    if L > 2: put(base, gline(L, 3, COPPER), W // 2 - TXT.width // 2 - 30 - L, y - 2); put(base, gline(L, 3, COPPER), W // 2 + TXT.width // 2 + 30, y - 2)

def fade_out(base, u):
    fo = clamp((u - (DUR - 0.3)) / 0.3)
    if fo > 0: base.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))

# ---------- 四個模板 ----------
HA = [0.30, 0.62, 0.94]
def tplA(u):   # 中央大拍手：大手掌拍三下，logo 從下面浮上來
    b = Image.new("RGBA", (W, H), CREAM + (255,))
    ph = clap_phase(u, HA); pop = max([1 + 0.06 * (1 - ease((u - h) / 0.2)) for h in HA if 0 <= u - h < 0.2] + [1.0])
    pair(b, W // 2, 610, int(330 * pop), ph)
    for h in HA: burst(b, W // 2, 560, 330, u - h)
    for k, h in enumerate(HA): sparkle(b, W // 2 + (-250, 250, 0)[k], 400 + (0, 30, -60)[k], 26, clamp((u - h) / 0.15) * (1 - clamp((u - h - 0.6) / 0.4)))
    logo_block(b, u, 1060, 360, 0.55); tagline(b, u, 1340, 1.0); fade_out(b, u); return b

HB_L = [0.30, 0.78, 1.26]; HB_R = [0.54, 1.02, 1.50]
def tplB(u):   # 左右拍手：logo 置中，左右兩對手掌輪流拍
    b = Image.new("RGBA", (W, H), CREAM + (255,))
    logo_block(b, u, 880, 430, 0.0)
    for cx, hits, tl in ((290, HB_L, -6), (790, HB_R, 6)):
        a = ease(u / 0.3); pair(b, cx, 500, 170, clap_phase(u, hits), a, tl)
        for h in hits: burst(b, cx, 470, 170, u - h)
    tagline(b, u, 1300, 0.5); fade_out(b, u); return b

rng = np.random.default_rng(4)
SPOTS = [(150, 420), (930, 430), (110, 1400), (970, 1380), (330, 1560), (750, 1570), (540, 330)]
OFFS = [0.00, 0.08, 0.14, 0.05, 0.11, 0.17, 0.03]
def tplC(u):   # 掌聲滿版：logo 置中，四周一群小手掌此起彼落鼓掌
    b = Image.new("RGBA", (W, H), CREAM + (255,))
    logo_block(b, u, 900, 430, 0.15); tagline(b, u, 1220, 0.55)
    for (x, y), o in zip(SPOTS, OFFS):
        hits = [o + 0.25 + 0.27 * k for k in range(9)]
        a = ease((u - o) / 0.25); s = 0.7 + 0.3 * a
        pair(b, x, y, int(120 * s), clap_phase(u, hits, 0.08, 0.12), a)
        for h in hits: burst(b, x, y - 18, 120, u - h, 0.7)
    fade_out(b, u); return b

HD = [0.35, 0.70, 1.05, 1.40]
WORDS = ["姐夫", "嚴選", "為您", "挑選"]
WIM = [text_img([(w, COPPER)], F(SERIF, 96), stroke=0, glow=1, shadow=0.0) for w in WORDS]
def tplD(u):   # 拍手跳字：每拍一下跳出兩個字，最後 logo 出現
    b = Image.new("RGBA", (W, H), CREAM + (255,))
    pmove = ease((u - 1.55) / 0.45)
    pair(b, W // 2, int(520 - 120 * pmove), int(260 - 90 * pmove), clap_phase(u, HD))
    for h in HD: burst(b, W // 2, int(480 - 120 * pmove), int(260 - 90 * pmove), u - h)
    ww = sum(i.width for i in WIM) + 30 * 3; x = (W - ww) // 2
    for k, (h, im) in enumerate(zip(HD, WIM)):
        v = clamp((u - h) / 0.18); s = 1.0 + 0.35 * (1 - ease(v)) if v < 1 else 1.0
        if v > 0:
            i2 = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            put(b, i2, x + (im.width - i2.width) // 2, 1360 - i2.height // 2, v)
        x += im.width + 30
    logo_block(b, u, 980, 340, 1.65); fade_out(b, u); return b


LBG = (239, 230, 223); LINK = (178, 127, 88)       # logo 本身的底色與線條色
HE = [0.30, 0.62, 0.94]
def tplE(u):   # logo 色系：大手掌拍三下，再縮進 logo 的手掌圖案裡，logo 接著出現
    b = Image.new("RGBA", (W, H), LBG + (255,))
    m = ease((u - 1.05) / 0.45)                                   # 1.05 秒起往 logo 縮
    cy = int(600 + (775 - 600) * m); h = int(320 + (150 - 320) * m)
    ph = clap_phase(u, HE + [1.32]); a = 1 - ease((u - 1.35) / 0.25)
    if a > 0:
        pair(b, W // 2, cy, h, ph, a, 0, LBG)
        for t_ in HE: burst(b, W // 2, cy - 50, h, u - t_)
    for k, t_ in enumerate(HE): sparkle(b, W // 2 + (-240, 240, 0)[k], 390 + (0, 30, -50)[k], 24, clamp((u - t_) / 0.15) * (1 - clamp((u - t_ - 0.6) / 0.4)), LINK)
    lg = LOGO.copy(); lg.thumbnail((620, 460), Image.LANCZOS)
    v = ease((u - 1.30) / 0.35)
    if v > 0:
        s_ = 1.0 + 0.06 * math.sin(clamp((u - 1.30) / 0.35) * math.pi)
        l2 = lg.resize((int(lg.width * s_), int(lg.height * s_)), Image.LANCZOS); put(b, l2, (W - l2.width) // 2, 900 - l2.height // 2, v)
    sparkle(b, W // 2 + 150, 650, 30, clamp((u - 1.6) / 0.2) * (1 - clamp((u - 2.2) / 0.4)), LINK)
    tagline(b, u, 1225, 1.75); fade_out(b, u); return b

HF = [0.55, 0.90, 1.25]
RATE = text_img([("三個巴掌｜值得吃", LINK)], F(SERIF, 64), stroke=0, glow=1, shadow=0.0)
def tplF(u):   # 評分片尾：logo 在上，三對手掌同時一起拍三下，下面「三個巴掌｜值得吃」
    b = Image.new("RGBA", (W, H), LBG + (255,))
    lg = LOGO.copy(); lg.thumbnail((560, 400), Image.LANCZOS)
    v = ease(u / 0.35); put(b, lg, (W - lg.width) // 2, 700 - lg.height // 2, v)
    ph = clap_phase(u, HF); pop = max([1 + 0.07 * (1 - ease((u - h) / 0.2)) for h in HF if 0 <= u - h < 0.2] + [1.0])
    for k, cx in enumerate((250, 540, 830)):
        a = ease((u - 0.15 - 0.08 * k) / 0.3); hh = int(205 * pop)
        clap_pair(b, cx - 20, 1265, hh, ph, LINK, LBG, a)
        for h in HF: burst(b, cx, 1265 - 200, 140, u - h, a)
    vr = ease((u - 1.35) / 0.4); sc = 1.0 + 0.25 * (1 - vr)
    r2 = RATE.resize((int(RATE.width * sc), int(RATE.height * sc)), Image.LANCZOS); put(b, r2, (W - r2.width) // 2, 1440 - r2.height // 2, vr)
    L = int(150 * ease((u - 1.5) / 0.6))
    if L > 2: put(b, gline(L, 3, LINK), W // 2 - RATE.width // 2 - 30 - L, 1438); put(b, gline(L, 3, LINK), W // 2 + RATE.width // 2 + 30, 1438)
    fade_out(b, u); return b

TPL = {"F": (tplF, HF), "E": (tplE, HE + [1.32]), "A": (tplA, HA), "B": (tplB, HB_L + HB_R), "C": (tplC, None), "D": (tplD, HD)}

# ---------- 拍手聲 ----------
def clap_snd(sr, seed):
    r = np.random.default_rng(seed); n = int(sr * 0.12); t = np.arange(n) / sr; out = np.zeros(n, np.float32)
    for k, dt in enumerate((0.0, 0.004, 0.009)):
        i0 = int(dt * sr); nz = r.normal(0, 1, n - i0)
        sp = np.fft.rfft(nz); fr = np.fft.rfftfreq(len(nz), 1 / sr); sp *= np.exp(-((fr - 1500) / 900) ** 2)
        out[i0:] += np.fft.irfft(sp, len(nz)) * np.exp(-t[:n - i0] * (55 + 15 * k)) * (1 - 0.25 * k)
    return out / (np.abs(out).max() + 1e-9)

def audio(name, out):
    sr = 48000; N = int(DUR * sr); a = np.zeros(N, np.float32)
    if name == "C":
        for o in OFFS:
            for k in range(9):
                th = o + 0.25 + 0.27 * k; s = clap_snd(sr, int(th * 1000)) * 0.32; i0 = int(th * sr); a[i0:i0 + len(s)] += s[:max(0, N - i0)]
    else:
        for th in TPL[name][1]:
            s = clap_snd(sr, int(th * 1000)) * 0.8; i0 = int(th * sr); a[i0:i0 + len(s)] += s[:max(0, N - i0)]
    fade = np.ones(N, np.float32); fade[-int(0.3 * sr):] = np.linspace(1, 0, int(0.3 * sr)); a *= fade
    a = a / (np.abs(a).max() + 1e-9) * 0.8; sf.write(out, np.stack([a, a], 1), sr)

if __name__ == "__main__":
    name = sys.argv[1]; f, _ = TPL[name]
    vid = os.path.join(HERE, f"tpl{name}_v.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        fr = f(i / FPS).convert("RGB"); p.stdin.write(fr.tobytes())
        if i in (9, 18, 30, 50, 75): fr.resize((270, 480)).save(os.path.join(HERE, f"s{name}_{i:02d}.jpg"), quality=85)
    p.stdin.close(); p.wait(); audio(name, os.path.join(HERE, f"tpl{name}_a.wav")); print("ok", name)
