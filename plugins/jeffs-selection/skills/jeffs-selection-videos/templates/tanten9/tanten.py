# 姐夫探店｜風格 B 職人紀錄（v9：無黑邊、上下漸層、字置中偏下、粗黑體鉤子＋宋體分段、0.3 秒溶接、資訊頁、蓋章片尾）
import subprocess, math, json, sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
B = 0.6502                     # lose-it 約 92 BPM，一拍
X = 0.3                        # 溶接
SERIF = ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 3)
SANS = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 3)
SANSB = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 3)
WARM = (252, 248, 240); GOLD = (205, 170, 110); YEL = (255, 208, 64); INK = (22, 16, 12)
CREAM = (246, 242, 233); COPPER = (179, 127, 88)
LOGO_SRC = os.path.join(HERE, "assets", "logo.jpg")

def F(spec, size): return ImageFont.truetype(spec[0], size, index=spec[1])
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)

# ---------- 字 ----------
def text_img(parts, font, stroke=4, glow=10, track=0, shadow=0.55):
    """parts: [(文字, 顏色)]；回傳帶細邊＋貼字淡光暈的 RGBA"""
    f = F(*font) if isinstance(font, tuple) and isinstance(font[0], tuple) else font
    chars = [(ch, c) for t, c in parts for ch in t]
    widths = [f.getlength(ch) + track for ch, _ in chars]
    w = int(sum(widths) - track + 2 * (stroke + glow) + 8); asc, desc = f.getmetrics(); h = asc + desc + 2 * (stroke + glow) + 8
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = stroke + glow + 4
    for (ch, c), cw in zip(chars, widths):
        d.text((x, stroke + glow + 2), ch, font=f, fill=c + (255,), stroke_width=stroke, stroke_fill=INK + (255,)); x += cw
    a = im.getchannel("A")
    g = Image.new("RGBA", im.size, INK + (0,)); g.putalpha(a.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: int(v * shadow)))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(g); out.alpha_composite(im)
    return out.crop(out.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox())

def vtext(txt, font, color=WARM, gap=6):
    ims = [text_img([(ch, color)], font) for ch in txt]
    w = max(i.width for i in ims); h = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); y = 0
    for i in ims: out.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height + gap
    return out

def put(base, im, x, y, a=1.0):
    if a <= 0: return
    if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(x), int(y)))

def putc(base, im, cy, a=1.0, dy=0): put(base, im, (W - im.width) // 2, cy - im.height // 2 + dy, a)

def gline(L, th=3, col=GOLD):
    im = Image.new("RGBA", (max(int(L), 1), th), col + (255,)); return im

# ---------- logo ----------
def keyed_logo():
    im = Image.open(LOGO_SRC).convert("RGB"); a = np.asarray(im).astype(np.float32)
    bg = np.median(np.concatenate([a[:40, :40].reshape(-1, 3), a[-40:, -40:].reshape(-1, 3)]), 0)
    d = np.sqrt(((a - bg) ** 2).sum(-1)); al = np.clip((d - 10) / 60, 0, 1)
    rgba = np.dstack([np.broadcast_to(np.array(COPPER, np.float32), a.shape[:2] + (3,)) * 0 + a, al * 255]).astype(np.uint8)
    out = Image.fromarray(rgba, "RGBA"); return out.crop(out.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
LOGO = keyed_logo()
def round_logo(sz=196):
    c = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.ellipse((0, 0, sz - 1, sz - 1), fill=CREAM + (235,))
    lg = LOGO.copy(); lg.thumbnail((int(sz * 0.74), int(sz * 0.74)), Image.LANCZOS); c.alpha_composite(lg, ((sz - lg.width) // 2, (sz - lg.height) // 2))
    c.putalpha(c.getchannel("A").point(lambda v: int(v * 0.9))); return c
RLOGO = round_logo()

# ---------- 調色：明亮電影感（暗部偏青、亮部偏暖、對比略高、飽和 0.9）＋暗角＋顆粒＋上下漸層 ----------
xs = np.arange(256) / 255.0
def curve(gain, lift, gamma):
    y = np.clip(xs * gain + lift, 0, 1) ** gamma; y = y + 0.10 * (y - 0.5) * (1 - abs(2 * y - 1))  # 中段略加對比
    return (np.clip(y, 0, 1) * 255).astype(np.uint8)
LUT = [curve(1.06, 0.010, 0.90), curve(1.05, 0.012, 0.92), curve(1.02, 0.024, 0.95)]
L2 = [curve(1.0, 0.0, 1.0) for _ in range(3)]
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.30 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2, 0, 1) ** 1.3).astype(np.float32)
GRAD = np.ones(H, np.float32); ty = np.arange(H)
GRAD *= 1 - 0.55 * np.clip((330 - ty) / 330, 0, 1) ** 1.4          # 上方漸層壓暗（logo 區）
GRAD *= 1 - 0.62 * np.clip((ty - 1380) / 540, 0, 1) ** 1.3         # 下方漸層壓暗（字區）
SHADE = (VIG * GRAD[:, None])[..., None]
rng = np.random.default_rng(7); GRAIN = [rng.normal(0, 5.5, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
def grade(fr, i):
    a = np.asarray(fr.convert("RGB")); o = np.empty_like(a)
    for c in range(3): o[..., c] = LUT[c][a[..., c]]
    o = o.astype(np.float32); lum = o.mean(-1, keepdims=True)
    o = lum + (o - lum) * 0.9
    sh = np.clip(1 - lum / 140, 0, 1); o[..., 2:3] += 6 * sh; o[..., 0:1] -= 3 * sh        # 暗部偏青
    hi = np.clip((lum - 150) / 105, 0, 1); o[..., 0:1] += 5 * hi; o[..., 2:3] -= 4 * hi       # 亮部偏暖
    g = GRAIN[(i // 3) % 6]; g = np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
    o = o * SHADE + g
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert("RGBA")

# ---------- 素材 ----------
class VidSrc:
    """依序讀影片影格（已自動轉正為 1080x1920），可緩慢推近"""
    def __init__(s, path, ss, dur, zoom=(1.0, 1.06), fit="cover", speed=1.0):
        s.path, s.ss, s.dur, s.zoom, s.speed = path, ss, dur, zoom, speed; s.p = None; s.n = 0; s.last = None
    def open(s, lead):
        s.lead = lead; ss = max(0, s.ss - lead / s.speed)
        s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", s.path, "-t", f"{(s.dur + 2 * X + 0.5) / s.speed:.3f}",
                                "-vf", f"setpts=PTS*{s.speed},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    def frame(s, u):
        if s.p is None: s.open(X / 2)
        b = s.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: s.last = Image.frombuffer("RGB", (W, H), b)
        return zoomed(s.last, s.zoom, u / s.dur)
    def close(s):
        if s.p: s.p.stdout.close(); s.p.wait()

class ImgSrc:
    def __init__(s, path, dur, zoom=(1.0, 1.07), fit="cover", focus=(0.5, 0.5)):
        im = Image.open(path).convert("RGB"); s.dur, s.zoom = dur, zoom
        if fit == "cover":
            sc = max(W / im.width, H / im.height); im2 = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
            x0 = int((im2.width - W) * focus[0]); y0 = int((im2.height - H) * focus[1]); s.img = im2.crop((x0, y0, x0 + W, y0 + H))
        else:   # 整張放進來，後面墊同張模糊放大
            sc = max(W / im.width, H / im.height); bg = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
            bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(30))
            bg = Image.blend(bg, Image.new("RGB", (W, H), (20, 16, 12)), 0.35)
            fg = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS); bg.paste(fg, (0, int((H - fg.height) * focus[1]))); s.img = bg
    def frame(s, u): return zoomed(s.img, s.zoom, u / s.dur)
    def close(s): pass

def zoomed(img, z, p):
    zz = z[0] + (z[1] - z[0]) * eio(clamp(p));
    if abs(zz - 1) < 1e-3: return img.copy()
    w2, h2 = W / zz, H / zz; x0, y0 = (W - w2) / 2, (H - h2) / 2
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w2, y0 + h2))

# ---------- 疊字效果 ----------
def fx_hook(base, u, dur, L1, L2):
    a = min(1.0, (dur - u) / 0.25); v1 = ease(u / 0.35); v2 = ease((u - 0.15) / 0.4)
    putc(base, L1, 1300, a * v1, int(26 * (1 - v1))); putc(base, L2, 1418, a * v2, int(30 * (1 - v2)))

def fx_caption(base, u, dur, main, sub=None, y_main=1330, y_sub=1440):
    a = min(1.0, (dur - u) / 0.22); v = ease((u - 0.15) / 0.45)
    putc(base, main, y_main, a * v, int(22 * (1 - v)))
    if sub is not None: vs = ease((u - 0.45) / 0.45); putc(base, sub, y_sub, a * vs, int(18 * (1 - vs)))

def fx_marquee(base, u, dur, strip, y=1445, label_title=None, y_title=1335):
    a = min(1.0, (dur - u) / 0.22)
    if label_title is not None: v = ease((u - 0.1) / 0.45); putc(base, label_title, y_title, a * v, int(20 * (1 - v)))
    x_l, x_r = 70, 1010 - 70; span = x_r - x_l
    p = clamp((u - 0.7) / max(0.1, dur - 1.6)); off = (strip.width - span) * eio(p) if strip.width > span else -(span - strip.width) / 2
    win = Image.new("RGBA", (span, strip.height), (0, 0, 0, 0)); win.alpha_composite(strip, (int(-off), 0))
    m = np.ones(span, np.float32); fz = 70; m[:fz] = np.linspace(0, 1, fz); m[-fz:] = np.linspace(1, 0, fz)
    al = np.asarray(win.getchannel("A")).astype(np.float32) * m[None, :]; win.putalpha(Image.fromarray(al.astype(np.uint8)))
    v = ease((u - 0.3) / 0.4); put(base, win, x_l, y - strip.height // 2 + int(16 * (1 - v)), a * v)

def fx_signature(base, u, dur, tag, small, cy=1380):
    if u < 0.1: base.paste((0, 0, 0, 255), (0, 0, W, H)); return
    a = min(1.0, (dur - u) / 0.3); v = ease((u - 0.1) / 0.6)
    band = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); bm = np.clip(1 - np.abs(np.linspace(-1, 1, 420)) ** 1.6, 0, 1) * 0.42 * a * v
    band.putalpha(Image.fromarray(np.tile((bm * 255).astype(np.uint8)[:, None], (1, W)))); base.alpha_composite(band, (0, cy + 20 - 210))
    sc = 1.08 - 0.08 * ease(u / dur); t2 = tag.resize((int(tag.width * sc), int(tag.height * sc)), Image.LANCZOS)
    putc(base, t2, cy, a * v)
    L = int(330 * ease((u - 0.35) / 0.8))
    if L > 4:
        for yy_ in (cy - 74, cy + 120):
            put(base, gline(L, 2), W // 2 - L, yy_, a * v); put(base, gline(L, 2), W // 2, yy_, a * v)
    vs = ease((u - 0.6) / 0.5); putc(base, small, cy + 86, a * vs)

def fx_closing(base, u, dur, vt, x=70, y=380, sub=None):
    a = 1.0; v = ease((u - 0.1) / 0.6)
    put(base, vt, x, y + int(30 * (1 - v)), a * v)
    if sub is not None: vs = ease((u - 0.5) / 0.5); putc(base, sub, 1445, vs)
    fo = clamp((u - (dur - 0.45)) / 0.45)
    if fo > 0: base.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))

# ---------- 資訊頁、片尾 ----------
def info_page(u, dur, info):
    b = Image.new("RGBA", (W, H), (14, 12, 11, 255))
    fi = min(1.0, u / 0.35); fo = min(1.0, (dur - u) / 0.3)
    y = info["y0"]
    for k, (kind, im, gap) in enumerate(info["rows"]):
        v = ease((u - 0.12 * k) / 0.45)
        if kind == "line":
            L = int(520 * ease((u - 0.25) / 0.7)); put(b, gline(L, 3), (W - L) // 2, y, fi * fo); y += gap; continue
        putc(b, im, y + im.height // 2, fi * fo * v, int(14 * (1 - v))); y += im.height + gap
    return b

def end_card(u, dur):
    b = Image.new("RGBA", (W, H), CREAM + (255,))
    lg = LOGO.copy(); lg.thumbnail((620, 460), Image.LANCZOS)
    s = 1.0 + 0.45 * (1 - ease(u / 0.22)) if u < 0.22 else 1.0 + 0.03 * math.sin(min(1, (u - 0.22) / 0.25) * math.pi) * (1 - min(1, (u - 0.22) / 0.25))
    a = clamp(u / 0.12)
    l2 = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS)
    put(b, l2, (W - l2.width) // 2, 860 - l2.height // 2, a)
    t = text_img([("姐夫嚴選為您挑選", COPPER)], F(SERIF, 54), stroke=0, glow=1, shadow=0.0)
    v = ease((u - 0.45) / 0.5); putc(b, t, 1205, v)
    L = int(170 * ease((u - 0.6) / 0.7))
    if L > 2: put(b, gline(L, 3, COPPER), W // 2 - t.width // 2 - 30 - L, 1203); put(b, gline(L, 3, COPPER), W // 2 + t.width // 2 + 30, 1203)
    fo = clamp((u - (dur - 0.35)) / 0.35)
    if fo > 0: b.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))
    return b

# ---------- 渲染 ----------
def render(segs, info, out, snaps=(), info_dur=3.6, end_dur=2.6):
    """segs: [{"src":VidSrc/ImgSrc, "beats":n, "fx":(func, args)}]，起點對齊拍點，段與段 0.3 秒溶接"""
    t = 0.0
    for sg in segs: sg["t0"] = t; sg["dur"] = sg["beats"] * B; sg["src"].dur = sg["dur"]; t += sg["dur"]
    MAIN = t; TOTAL = MAIN + info_dur + end_dur
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    NF = int(round(TOTAL * FPS)); active = {}
    for i in range(NF):
        tt = i / FPS
        if tt < MAIN:
            layers = []
            for k, sg in enumerate(segs):
                s0 = sg["t0"] - (X / 2 if k > 0 else 0); s1 = sg["t0"] + sg["dur"] + (X / 2 if k < len(segs) - 1 else 0)
                if s0 <= tt < s1:
                    u = tt - sg["t0"]
                    try: fr = sg["src"].frame(max(0, u)).convert("RGBA")
                    except AttributeError: raise RuntimeError(f"段 {k} 在 {tt:.2f} 秒讀不到影格：{getattr(sg['src'], 'path', '')} ss={getattr(sg['src'], 'ss', '')} closed={sg.get('closed')}")
                    fr = grade(fr, i)
                    if sg.get("fx"): f, args = sg["fx"]; f(fr, u, sg["dur"], *args)
                    w = 1.0
                    if k > 0 and tt < sg["t0"] + X / 2: w = (tt - (sg["t0"] - X / 2)) / X
                    if sg.get("hardin") and k > 0 and tt < sg["t0"]: w = 0.0
                    if sg.get("hardin") and tt >= sg["t0"]: w = 1.0
                    layers.append((fr, w))
                elif tt >= s1 and not sg.get("closed"): sg["src"].close(); sg["closed"] = True
            fr = layers[0][0]
            for l, w in layers[1:]: fr = Image.blend(fr, l, clamp(w)) if w < 1 else l
            fr.alpha_composite(RLOGO, (26, 26))
        elif tt < MAIN + info_dur: fr = info_page(tt - MAIN, info_dur, info)
        else: fr = end_card(tt - MAIN - info_dur, end_dur)
        rgb = fr.convert("RGB"); p.stdin.write(rgb.tobytes())
        if any(abs(tt - s) < 0.5 / FPS for s in snaps): rgb.resize((360, 640)).save(out.replace(".mp4", f"_snap_{tt:05.2f}.jpg"), quality=85)
    p.stdin.close(); p.wait()
    for sg in segs: sg["src"].close()
    return MAIN, TOTAL

# ---------- 聲音：配樂＋現場聲（壓低）＋招牌時刻低音＋蓋章聲 ----------
def synth(kind, sr=48000):
    if kind == "clap":
        sys.path.insert(0, os.path.join(HERE, "clap")); from claps import clap_snd; return clap_snd(sr, 7) * 0.9
    t = np.arange(int(sr * (1.6 if kind == "boom" else 0.5))) / sr
    if kind == "boom":
        f = 70 * np.exp(-t * 1.4) + 32; ph = 2 * np.pi * np.cumsum(f) / sr
        return (np.sin(ph) * np.exp(-t * 2.6) * 0.9).astype(np.float32)
    if kind == "shing":
        n = np.random.default_rng(1).normal(0, 1, len(t)); env = np.exp(-t * 7) * np.clip(t / 0.01, 0, 1)
        from numpy.fft import rfft, irfft
        spec = rfft(n); fr = np.fft.rfftfreq(len(n), 1 / sr); spec *= ((fr > 3500) & (fr < 9000)); return (irfft(spec, len(n)) * env * 0.25).astype(np.float32)
    if kind == "stamp":
        n = np.random.default_rng(2).normal(0, 1, len(t)); thump = np.sin(2 * np.pi * (90 * np.exp(-t * 18) + 45) * t) * np.exp(-t * 22)
        return ((thump * 0.9 + n * np.exp(-t * 60) * 0.25)).astype(np.float32)

def build_audio(segs_meta, total, bgm, out, sfx_events):
    import soundfile as sf
    sr = 48000; N = int(total * sr) + sr
    fx = np.zeros(N, np.float32)
    for at, kind, g in sfx_events:
        s = synth(kind) * g; i0 = int(at * sr); fx[i0:i0 + len(s)] += s[:max(0, N - i0)]
    sfxp = out + "_sfx.wav"; sf.write(sfxp, np.stack([fx, fx], 1), sr)
    ins = ["-i", bgm, "-i", sfxp]; parts = []; labels = []
    for k, m in enumerate(segs_meta):
        if m["path"] is None: continue
        ins += ["-i", m["path"]]; idx = len(ins) // 2 - 1
        d = m["dur"] + 0.3
        parts.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={m['ss']:.3f}:{m['ss'] + d:.3f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.15,afade=t=out:st={d - 0.2:.3f}:d=0.2,adelay={int(max(0, m['t0'] - 0.15) * 1000)}:all=1[a{k}]"); labels.append(f"[a{k}]")
    amb = f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad,atrim=0:{total:.3f},loudnorm=I=-30:TP=-8[amb]"
    fc = ";".join(parts) + ";" + amb + f";[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},afade=t=out:st={total - 1.6:.3f}:d=1.6,loudnorm=I=-18:TP=-3[m];" \
         f"[1:a]aformat=channel_layouts=stereo[s];[m][amb][s]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", fc, "-map", "[o]", "-ar", "48000", out], check=True)
