# 三巴掌片尾（2026-12-06 Jeff 選定 A2：Fluent 立體拍手＋「姐夫嚴選，為您挑選」，3.4 秒）｜手勢換成圖示庫的手：A Fluent 立體彩色（前手真的拍下去）、D Fluent 單色線條、J Phosphor 細線（整隻往前拍）
import sys, math, subprocess, numpy as np
import os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import claps as C
from claps import W, H, FPS, DUR, HF, clap_phase, burst, fade_out, put, putc, gline, ease, clamp, LOGO
from PIL import Image
P = os.path.join(HERE, "hands") + "/"
LBG, LINK, RATE = C.LBG, C.LINK, C.RATE

def load(n, h):
    im = Image.open(P + n).convert("RGBA"); s = h / im.height
    return im.resize((int(im.width * s), h), Image.LANCZOS)

HH = 250
A_BACK, A_FRONT, A_BURST = load("A_back.png", HH), load("A_front.png", HH), load("A_burst.png", HH)

def windup(u, pre=0.24, snap=0.08):
    """平常是合掌；每次拍之前往外張開、最後 snap 秒拍回去（1＝張最開）"""
    o = 0.0
    for th in HF:
        t0, t1 = th - pre, th - snap
        if t0 <= u < t1: o = max(o, ease((u - t0) / (t1 - t0)))
        elif t1 <= u < th: o = max(o, 1 - ease((u - t1) / snap))
    return o

def burst2(b, cx, cy, r, k, a, col):
    """拍到瞬間的放射短線（粗一點，手機上看得到）"""
    if not (0 <= k < 0.3): return
    e = ease(k / 0.3); al = (1 - e) * a; lay = Image.new("RGBA", b.size, (0, 0, 0, 0)); d = __import__("PIL.ImageDraw", fromlist=["x"]).Draw(lay)
    for ang in (-62, -32, -2, 28):
        rad = math.radians(ang - 90); r0 = r * (0.95 + 0.25 * e); r1 = r0 + r * 0.28
        d.line((cx + r0 * math.cos(rad), cy + r0 * math.sin(rad), cx + r1 * math.cos(rad), cy + r1 * math.sin(rad)), fill=col + (int(255 * al),), width=8)
    b.alpha_composite(lay)

def pop_at(u):
    return max([1 + 0.08 * (1 - ease((u - h) / 0.22)) for h in HF if 0 <= u - h < 0.22] + [1.0])

def rot(im, ang, pivot):
    """以 pivot（相對圖片）為支點轉 ang 度（正＝逆時針），回傳畫布與 pivot 在畫布上的位置"""
    pad = im.width
    cv = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); cv.alpha_composite(im, (pad, pad))
    c = (pivot[0] + pad, pivot[1] + pad)
    return cv.rotate(ang, resample=Image.BICUBIC, center=c), c

def draw_A(b, cx, cy, u, a):
    pop = pop_at(u); open_ = windup(u)
    # 後手（橘）往左微開，前手（黃）以手腕為支點往右張開，合掌時拍回原位
    for im, ang, piv, dx in ((A_BACK, 5 * open_, (0.62, 0.95), -6 * open_), (A_FRONT, -22 * open_, (0.70, 0.95), 14 * open_)):
        w, h = int(im.width * pop), int(im.height * pop); im2 = im.resize((w, h), Image.LANCZOS)
        pv = (piv[0] * w, piv[1] * h); r, c = rot(im2, ang, pv)
        put(b, r, cx - w / 2 + dx - (c[0] - pv[0]), cy - h / 2 - (c[1] - pv[1]), a)
    for hh in HF:            # 內建的藍色放射線只在拍到的瞬間閃一下
        k = u - hh
        if 0 <= k < 0.3:
            s = 0.85 + 0.3 * ease(k / 0.3); im = A_BURST.resize((int(A_BURST.width * s), int(A_BURST.height * s)), Image.LANCZOS)
            put(b, im, cx - im.width / 2 - 10, cy - im.height / 2 - 8, a * (1 - ease(k / 0.3)))

def draw_pump(icon):
    def f(b, cx, cy, u, a):
        pop = pop_at(u); o = windup(u)
        ang = 14 * o      # 拍之前往後仰，拍下去時壓回
        w, h = int(icon.width * pop), int(icon.height * pop); im2 = icon.resize((w, h), Image.LANCZOS)
        pv = (0.55 * w, 0.95 * h); r, c = rot(im2, ang, pv)
        put(b, r, cx - w / 2 - (c[0] - pv[0]), cy - h / 2 - (c[1] - pv[1]), a)
        for hh in HF: burst2(b, cx + 10, cy - 10, 150, u - hh, a, LINK)
    return f

def card(draw):
    def tpl(u):
        b = Image.new("RGBA", (W, H), LBG + (255,))
        lg = LOGO.copy(); lg.thumbnail((560, 400), Image.LANCZOS)
        v = ease(u / 0.35); put(b, lg, (W - lg.width) // 2, 700 - lg.height // 2, v)
        for k, cx in enumerate((250, 540, 830)):
            draw(b, cx, 1240, u, ease((u - 0.15 - 0.08 * k) / 0.3))
        vr = ease((u - 1.35) / 0.4); sc = 1.0 + 0.25 * (1 - vr)
        r2 = RATE.resize((int(RATE.width * sc), int(RATE.height * sc)), Image.LANCZOS); put(b, r2, (W - r2.width) // 2, 1440 - r2.height // 2, vr)
        L = int(150 * ease((u - 1.5) / 0.6))
        if L > 2: put(b, gline(L, 3, LINK), W // 2 - RATE.width // 2 - 30 - L, 1438); put(b, gline(L, 3, LINK), W // 2 + RATE.width // 2 + 30, 1438)
        fade_out(b, u); return b
    return tpl

# 品牌句：評分字下面再浮出「姐夫嚴選，為您挑選」（銅色），片尾拉長到 3.4 秒讓人讀完
C.DUR = DUR = 3.4
SIGN = C.text_img([("姐夫嚴選，為您挑選", C.COPPER)], C.F(C.SERIF, 54), stroke=0, glow=1, shadow=0.0)
def card_sign(draw):
    base = card(draw)
    def tpl(u):
        b = base(u)
        v = ease((u - 1.85) / 0.45)
        if v > 0:
            putc(b, SIGN, 1560 + int(14 * (1 - v)), v)
            fade_out(b, u)
        return b
    return tpl

TPL = {"A2": card_sign(draw_A), "A": card(draw_A), }
if __name__ == "__main__":
    name = sys.argv[1]; f = TPL[name]; out = os.path.join(HERE, f"tpl{name}_v.mp4")
    C.audio("F", os.path.join(HERE, "end_a.wav"))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", os.path.join(HERE, "end_a.wav"), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        fr = f(i / FPS).convert("RGB"); p.stdin.write(fr.tobytes())
        if i in (12, 16, 20, 60): fr.resize((270, 480)).save(os.path.join(HERE, f"s{name}_{i:02d}.jpg"), quality=85)
    p.stdin.close(); p.wait(); print("ok", name)
