# 姐夫探店｜風格 B 職人紀錄 v9（無黑邊、字置中下方、開頭鉤子）— 依老店薑母雞長版 v9 與專案文件 2026-11-21 規格
# 繼承 tanten.py 的素材、渲染、音訊；這裡改：調色、所有疊字位置與字級、收尾不用直排、資訊頁、片尾接三巴掌、不放現場原音
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tanten as T
from tanten import *

# ---------- 調色：v9 的低飽和、暗部偏青、亮部偏暖、整體明亮；下方字區漸層較深，上方 logo 區淡漸層 ----------
LUT9 = [T.curve(1.04, 0.028, 0.92), T.curve(1.04, 0.030, 0.93), T.curve(1.02, 0.036, 0.95)]
VIG9 = (1 - 0.16 * np.clip(((T.xx - W / 2) / (W * 0.62)) ** 2 + ((T.yy - H / 2) / (H * 0.62)) ** 2, 0, 1) ** 1.3).astype(np.float32)
G9 = np.ones(H, np.float32); ty = np.arange(H)
G9 *= 1 - 0.35 * np.clip((300 - ty) / 300, 0, 1) ** 1.4
G9 *= 1 - 0.70 * np.clip((ty - 1120) / 800, 0, 1) ** 1.15
SHADE9 = (VIG9 * G9[:, None])[..., None]
def grade9(fr, i):
    a = np.asarray(fr.convert("RGB")); o = np.empty_like(a)
    for c in range(3): o[..., c] = LUT9[c][a[..., c]]
    o = o.astype(np.float32); lum = o.mean(-1, keepdims=True)
    o = lum + (o - lum) * 0.80
    sh = np.clip(1 - lum / 140, 0, 1); o[..., 2:3] += 7 * sh; o[..., 1:2] += 2 * sh; o[..., 0:1] -= 4 * sh
    hi = np.clip((lum - 150) / 105, 0, 1); o[..., 0:1] += 5 * hi; o[..., 2:3] -= 4 * hi
    g = T.GRAIN[(i // 3) % 6]; g = np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None] * 0.8
    o = o * SHADE9 + g
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert("RGBA")
T.grade = grade9

# ---------- 字 ----------
S = lambda n: F(SANS, n); SE = lambda n: F(SERIF, n)
MAXW = 880
def fit(im, maxw=MAXW):
    if im.width <= maxw: return im
    s = maxw / im.width; return im.resize((maxw, int(im.height * s)), Image.LANCZOS)
GOLD9 = (232, 196, 128)
def gold(t, n=52): return fit(text_img([(t, GOLD9)], SE(n), stroke=3, glow=12, track=3, shadow=0.95))
def title(t, n=104): return fit(text_img([(t, WARM)], SE(n), stroke=3, glow=16, track=6, shadow=0.8))
def sub(t, n=52): return fit(text_img([(t, WARM)], SE(n), stroke=2, glow=10, track=2, shadow=0.8))
def hookline(parts, n=104): return fit(text_img(parts, S(n), stroke=7, glow=12, shadow=0.6), 900)

# 字區（畫面下方約五分之一）：金色小字 → 大標 → 字幕
Y_GOLD, Y_TITLE, Y_SUB = 1400, 1505, 1612

def fx_block(base, u, dur, g=None, t=None, s=None, y_title=Y_TITLE):
    """每段三行：金色小字（可省略）、白色大標、一行字幕；字從下方慢慢浮上來"""
    a = min(1.0, (dur - u) / 0.22)
    if g is not None: v = ease((u - 0.05) / 0.45); putc(base, g, y_title - 105, a * v, int(16 * (1 - v)))
    if t is not None: v = ease((u - 0.15) / 0.5); putc(base, t, y_title, a * v, int(22 * (1 - v)))
    if s is not None: v = ease((u - 0.45) / 0.45); putc(base, s, y_title + 107, a * v, int(16 * (1 - v)))

def fx_hook9(base, u, dur, L1, L2, tag=None):
    """開頭鉤子（也是封面）：第一格就有字；金色宋體「姐夫探店」＋兩行粗黑體，重點字黃色"""
    a = min(1.0, (dur - u) / 0.25)
    if tag is not None: putc(base, tag, 1290, a)
    putc(base, L1, 1408, a); putc(base, L2, 1530, a)

def fx_hook9_hold(base, u, dur, L1, L2, tag=None):
    """鉤子第二個鏡頭：字慢慢浮出"""
    a = min(1.0, (dur - u) / 0.25); v1 = ease(u / 0.35); v2 = ease((u - 0.15) / 0.4)
    if tag is not None: putc(base, tag, 1290, a * v1)
    putc(base, L1, 1408, a * v1, int(20 * (1 - v1))); putc(base, L2, 1530, a * v2, int(24 * (1 - v2)))

def fx_marquee9(base, u, dur, strip, g=None, t=None):
    """店名大標＋最下方跑馬燈帶出地址和交通（由右往左，頭尾各停一下，兩端淡出）"""
    fx_block(base, u, dur, g, t, None)
    T.fx_marquee(base, u, dur, strip, y=Y_SUB + 4)

def fx_signature9(base, u, dur, tag, small, cy=1480):
    T.fx_signature(base, u, dur, tag, small, cy)

def fx_closing9(base, u, dur, g, t, s=None, y_title=Y_TITLE):
    """收尾：不用直排，置中三行，最後淡到黑"""
    fx_block(base, u, dur + 10, g, t, s, y_title)
    fo = clamp((u - (dur - 0.45)) / 0.45)
    if fo > 0: base.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))

# ---------- 資訊頁（v9：店名置中＋金色副標＋短金線，下面「標籤 內容」靠左排列） ----------
def info_page9(u, dur, info):
    b = Image.new("RGBA", (W, H), (14, 12, 11, 255))
    fi = min(1.0, u / 0.35); fo = min(1.0, (dur - u) / 0.3); A = fi * fo
    y = info.get("y0", 560)
    nm = info["name"]; v = ease(u / 0.5); putc(b, nm, y, A * v, int(14 * (1 - v))); y += nm.height // 2 + 44
    if info.get("tagline") is not None:
        tg = info["tagline"]; v = ease((u - 0.1) / 0.5); putc(b, tg, y, A * v); y += tg.height // 2 + 40
    L = int(140 * ease((u - 0.2) / 0.6))
    if L > 2: put(b, gline(L, 3), (W - L) // 2, y, A)
    y += 70
    x0 = info.get("x0", 80)
    for k, (lab, vals) in enumerate(info["rows"]):
        v = ease((u - 0.25 - 0.1 * k) / 0.45)
        put(b, lab, x0, y - lab.height // 2 + int(12 * (1 - v)), A * v)
        for j, val in enumerate(vals):
            put(b, val, x0 + lab.width + 22, y - val.height // 2 + int(12 * (1 - v)), A * v)
            y += info.get("lh", 70) if j < len(vals) - 1 else 0
        y += info.get("rg", 92)
    return b
T.info_page = info_page9
def lab(t): return text_img([(t, GOLD)], SE(44), stroke=1, glow=4, shadow=0.5)
def val(t, n=46): return text_img([(t, WARM)], SE(n), stroke=1, glow=4, shadow=0.5)

# ---------- 聲音：只放配樂＋音效，不放現場原音（沒有姐夫講話的段落） ----------
def _build_audio_nomb(total, bgm, out, sfx_events):
    import soundfile as sf
    sr = 48000; N = int(total * sr) + sr
    fx = np.zeros(N, np.float32)
    for at, kind, g in sfx_events:
        s_ = T.synth(kind) * g; i0 = int(at * sr); fx[i0:i0 + len(s_)] += s_[:max(0, N - i0)]
    sfxp = out + "_sfx.wav"; sf.write(sfxp, np.stack([fx, fx], 1), sr)
    fc = (f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},afade=t=out:st={total - 1.6:.3f}:d=1.6,loudnorm=I=-17:TP=-3[m];"
          f"[1:a]aformat=channel_layouts=stereo[s];[m][s]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", bgm, "-i", sfxp, "-filter_complex", fc, "-map", "[o]", "-ar", "48000", out], check=True)
build_audio9 = _build_audio_nomb

# 背景音樂：Jeff 電腦「下載\圖庫素材\背景音樂」的「通用_lose-it」，放進容器後設定 TANTEN_BGM
BGM = os.environ.get("TANTEN_BGM", "lose-it.mp3")
TAG = gold("姐夫探店", 54)

# ---------- 可指定取景位置的推近（fy：0 上、0.5 中、1 下；主體太低時把畫面往上推，讓字落在空處） ----------
def zoomed_f(img, z, p, fy=0.5):
    zz = z[0] + (z[1] - z[0]) * T.eio(clamp(p))
    if abs(zz - 1) < 1e-3: return img.copy()
    w2, h2 = W / zz, H / zz; x0 = (W - w2) / 2; y0 = (H - h2) * fy
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w2, y0 + h2))
class VidSrcF(T.VidSrc):
    def __init__(s, path, ss, dur, zoom=(1.0, 1.05), speed=1.0, fy=0.5):
        super().__init__(path, ss, dur, zoom, speed=speed); s.fy = fy
    def frame(s, u):
        if s.p is None: s.open(T.X / 2)
        b = s.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: s.last = Image.frombuffer("RGB", (W, H), b)
        return zoomed_f(s.last, s.zoom, u / s.dur, s.fy)

# ---------- 片尾：資訊頁後接三巴掌評分片尾（畫面＋拍手聲） ----------
CLAP_V = os.path.join(T.HERE, "clap", "tplA2_v.mp4"); CLAP_D = 3.4; CLAP_HITS = [0.55, 0.90, 1.25]
def finish(raw, MAIN, out, sig_t0=None, info_dur=3.6):
    cut = MAIN + info_dur; TOTAL = cut + CLAP_D
    ev = [(cut + h - 0.005 * k, "clap", 0.45) for h in CLAP_HITS for k in range(3)]
    if sig_t0 is not None: ev = [(sig_t0 + 0.08, "boom", 0.55), (sig_t0 + 0.12, "shing", 0.5)] + ev
    wav = raw.replace(".mp4", "_a9.wav"); build_audio9(TOTAL, BGM, wav, ev)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", CLAP_V, "-i", wav, "-filter_complex",
                    f"[0:v]trim=0:{cut:.3f},setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]",
                    "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    return TOTAL

def blk(g=None, t=None, s=None, n=104, y=Y_TITLE):
    return (fx_block, (gold(g) if g else None, title(t, n) if t else None, sub(s) if s else None, y))
