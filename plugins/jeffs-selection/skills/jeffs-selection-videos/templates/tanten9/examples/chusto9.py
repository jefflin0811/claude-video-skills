# 姐夫探店｜CHUSTO Spanish Bar & Vinoteca（惠比壽）— v9 版型，菜名與價格依 2026/12/05 帳單
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from tanten9 import *
D = os.environ.get("SRC_DIR", "./素材/") + "/"  # 素材資料夾
V = lambda n: D + f"s{n}.mp4"
SN = lambda n: F(SANS, n)

# 開頭鉤子（封面）：牛排滿版，畫面往上推讓字落在盤緣
H1 = hookline([("惠比壽美食", (255, 255, 255))], 116)
H2 = hookline([("CHUSTO", YEL), ("（西班牙料理）", (255, 255, 255))], 96)
K1 = hookline([("惠比壽站走路 ", (255, 255, 255)), ("2 分鐘", YEL)], 92)
K2 = hookline([("西班牙餐酒館 ", (255, 255, 255)), ("CHUSTO", YEL)], 96)

def fx_store(base, u, dur):
    """店家資訊（姐夫要大一點、明顯一點）：店名大字＋地址、交通，置中靜態"""
    a = min(1.0, (dur - u) / 0.25)
    rows = [(ST_NAME, 1300), (ST_SUB, 1408), (ST_ADDR, 1505), (ST_MRT, 1590)]
    for k, (im, cy) in enumerate(rows):
        v = ease((u - 0.1 - 0.12 * k) / 0.45); putc(base, im, cy, a * v, int(18 * (1 - v)))
ST_NAME = title("CHUSTO", 128)
ST_SUB = gold("Spanish Bar & Vinoteca", 50)
ST_ADDR = fit(text_img([("地址 ", GOLD), ("東京都澀谷區東 3-26-1（3 樓）", WARM)], SE(52), stroke=2, glow=10, shadow=0.8))
ST_MRT = fit(text_img([("交通 ", GOLD), ("惠比壽站西口步行約 2 分鐘", WARM)], SE(52), stroke=2, glow=10, shadow=0.8))

blk = lambda g=None, t=None, s=None, n=104: (fx_block, (gold(g) if g else None, title(t, n) if t else None, sub(s) if s else None))
segs = [
    dict(src=VidSrcF(V(1548), 0.0, 0, (1.12, 1.16), fy=1.0), beats=5, fx=(fx_hook9, (H1, H2, TAG)), path=V(1548), ss=0.0),
    dict(src=VidSrcF(V(1554), 0.0, 0, (1.0, 1.05)), beats=5, fx=(fx_hook9_hold, (K1, K2)), path=V(1554), ss=0.0),
    dict(src=VidSrcF(V(1491), 1.0, 0, (1.0, 1.04)), beats=6, fx=(fx_store, ()), path=V(1491), ss=1.0),
    dict(src=VidSrcF(V(1493), 0.3, 0, (1.0, 1.04)), beats=5, fx=blk(None, "窗外電車搭配著美食", "讓人著迷", 96), path=V(1493), ss=0.3),
    dict(src=VidSrcF(V(1502), 0.15, 0, (1.0, 1.05)), beats=4, fx=blk("Jamón Serrano｜¥1,320", "西班牙生火腿"), path=V(1502), ss=0.15),
    dict(src=VidSrcF(V(1511), 0.5, 0, (1.0, 1.05)), beats=5, fx=blk("Escabeche｜¥1,980", "鮮魚薄切冷盤", "酸甜醬汁搭配生魚（必點）"), path=V(1511), ss=0.5),
    dict(src=VidSrcF(V(1518), 0.15, 0, (1.0, 1.05)), beats=3, fx=blk("Ensalada de Tomate｜¥990", "番茄沙拉"), path=V(1518), ss=0.15),
    dict(src=VidSrcF(V(1524), 0.0, 0, (1.0, 1.05)), beats=3, fx=blk("Rabas｜¥2,530", "炸花枝圈"), path=V(1524), ss=0.0),
    dict(src=VidSrcF(V(1535), 0.1, 0, (1.0, 1.05), speed=1.6), beats=6, fx=blk("西班牙燉飯｜¥3,960", "米粒吸滿蝦湯的鮮味", "搭配個鍋巴～也是必點的菜", 92), path=V(1535), ss=0.1),
    dict(src=VidSrcF(V(1500), 0.15, 0, (1.0, 1.05)), beats=4, fx=blk("每 10g ¥269", "北海道短角牛", "上桌前先看生肉，這次點了 550g"), path=V(1500), ss=0.15),
    dict(src=VidSrcF(V(1519), 0.2, 0, (1.0, 1.06)), beats=4, fx=blk(None, "炭火燒烤"), path=V(1519), ss=0.2),
    dict(src=VidSrcF(V(1520), 0.0, 0, (1.0, 1.05)), beats=3, fx=None, path=V(1520), ss=0.0),
    dict(src=VidSrcF(V(1540), 0.6, 0, (1.0, 1.05)), beats=4, fx=blk(None, "烤好現切"), path=V(1540), ss=0.6),
    dict(src=VidSrcF(V(1531), 0.2, 0, (1.0, 1.05)), beats=4, fx=blk(None, "挑一把喜歡的牛排刀", None, 96), path=V(1531), ss=0.2),
    dict(src=VidSrcF(V(1548), 4.2, 0, (1.10, 1.14), fy=1.0), beats=6,
         fx=(fx_signature9, (title("炭烤北海道短角牛", 96), gold("姐夫嚴選・東京惠比壽", 46), 1470)), path=V(1548), ss=4.2, hardin=True),
    dict(src=VidSrcF(V(1493), 12.0, 0, (1.0, 1.05)), beats=5,
         fx=(fx_closing9, (gold("姐夫嚴選・東京惠比壽"), title("必點炭烤乾式熟成牛排", 92), None)), path=V(1493), ss=12.0),
]
info = dict(y0=430, lh=62, rg=80, name=title("CHUSTO", 110), tagline=gold("Spanish Bar & Vinoteca", 46), rows=[
    (lab("地址"), [val("東京都澀谷區東 3-26-1"), val("丹後町ビルヂング 3 樓")]),
    (lab("交通"), [val("惠比壽站西口步行約 2 分鐘")]),
    (lab("電話"), [val("03-6712-6946")]),
    (lab("營業"), [val("週二～週五 17:00～23:30"), val("週六、日 11:30～14:30／17:00～22:00", 42), val("週一公休")]),
    (lab("必點"), [val("炭烤北海道短角牛"), val("西班牙燉飯")]),
    (lab("消費"), [val("5 人 ¥27,500（含稅）"), val("每人約 ¥5,500")]),
])
raw = D + "chusto_v9raw.mp4"
snaps = [0.0, 1.0, 4.0, 8.0, 11.5, 14.5, 18.0, 21.5, 23.5, 26.5, 30.0, 33.0, 37.0, 39.5, 43.0, 47.0, 50.0, 51.5] if len(sys.argv) > 1 else ()
MAIN, _ = render(segs, info, raw, snaps, end_dur=0.2)
sig_t0 = [g for g in segs if g.get("hardin")][0]["t0"]
TOTAL = finish(raw, MAIN, os.path.join(os.environ.get("OUT_DIR", "."), "姐夫探店_CHUSTO_惠比壽_v9.mp4"), sig_t0)
print(MAIN, TOTAL)
