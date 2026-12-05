# 側面手掌（拍手用）：手腕在原點、指尖朝上、掌心朝右；超取樣畫線再縮小
import math
from PIL import Image, ImageDraw
def bez(p0, p1, p2, p3, n=24):
    return [((1-t)**3*p0[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t**2*p2[0]+t**3*p3[0], (1-t)**3*p0[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t**2*p2[1]+t**3*p3[1]) for t in [i/n for i in range(n+1)]]
def hand_shape(h):
    """回傳手的輪廓點（相對手腕，單位像素）、指縫線、拇指線"""
    T = 0.25 * h          # 手的厚度（側面）
    pts = []
    pts += bez((-T*0.55, 0), (-T*0.62, -0.35*h), (-T*0.60, -0.70*h), (-T*0.30, -0.93*h))      # 手背
    pts += bez((-T*0.30, -0.93*h), (-T*0.05, -1.03*h), (T*0.45, -1.00*h), (T*0.52, -0.86*h))   # 指尖圓弧
    pts += bez((T*0.52, -0.86*h), (T*0.58, -0.66*h), (T*0.50, -0.52*h), (T*0.48, -0.44*h))     # 掌心側（手指）
    pts += bez((T*0.48, -0.44*h), (T*0.95, -0.42*h), (T*1.02, -0.22*h), (T*0.62, -0.12*h))     # 拇指
    pts += bez((T*0.62, -0.12*h), (T*0.45, -0.06*h), (T*0.50, 0), (T*0.45, 0.02*h))            # 掌根到手腕
    fingers = [bez((T*(0.40 - 0.22*k), -0.86*h + 0.02*h*k), (T*(0.25 - 0.22*k), -0.80*h), (T*(0.20 - 0.22*k), -0.70*h), (T*(0.18 - 0.22*k), -(0.62 - 0.04*k)*h), 10) for k in range(3)]
    thumb_line = bez((T*0.48, -0.44*h), (T*0.30, -0.36*h), (T*0.25, -0.26*h), (T*0.35, -0.16*h), 10)
    return pts, fingers, thumb_line
def hand_img(h, line, fill, mirror=False, ss=4):
    """畫在 2h×2h 畫布，手腕在畫布中心"""
    S = 2 * h * ss; c = h * ss
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts, fingers, th = hand_shape(h * ss); m = -1 if mirror else 1
    P = [(c + m * x, c + y) for x, y in pts]
    lw = max(2, int(h * 0.045 * ss))
    d.polygon(P, fill=fill + (255,))
    d.line(P + [P[0]], fill=line + (255,), width=lw, joint="curve")
    for f in fingers + [th]: d.line([(c + m * x, c + y) for x, y in f], fill=line + (255,), width=int(lw * 0.8), joint="curve")
    return im.resize((2 * h, 2 * h), Image.LANCZOS)

def clap_pair(base, cx, cy, h, ph, line, fill, a=1.0, tilt=-28):
    """像 👏 的斜向拍手：後手固定斜放，前手以手腕為支點往後手拍上去；ph 0 張開、1 合掌"""
    back = hand_img(h, line, fill, mirror=False)          # 掌心朝右
    front = hand_img(h, line, fill, mirror=True)          # 掌心朝左
    T = 0.25 * h
    rb = back.rotate(-tilt, resample=Image.BICUBIC, center=(h, h))
    ang_f = tilt + (1 - ph) * 46                          # 張開時前手往右外翻
    rf = front.rotate(-ang_f, resample=Image.BICUBIC, center=(h, h))
    # 兩手腕位置：前手手腕在後手手腕右側一點
    rad = math.radians(tilt)
    bx, by = cx - int(T * 0.55), cy
    fx, fy = cx + int(T * 0.55 + 0.04 * h), cy + int(0.03 * h)
    def put(im, x, y):
        if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        base.alpha_composite(im, (int(x - h), int(y - h)))
    put(rb, bx, by); put(rf, fx, fy)
