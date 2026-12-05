# 姐夫探店｜ONIBUS COFFEE 中目黒店 — v9 版型
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from tanten9 import *
D = os.environ.get("SRC_DIR", "./素材/") + "/"  # 素材資料夾; K = [D + f"k{i}.mp4" for i in range(5)]
H1 = hookline([("中目黑站走路 ", (255, 255, 255)), ("3 分鐘", YEL)], 96)
H2 = hookline([("ONIBUS ", YEL), ("COFFEE", (255, 255, 255))], 112)
strip = text_img([("地址  ", GOLD), ("東京都目黑區上目黑 2-14-1", WARM), ("　　　交通  ", GOLD), ("中目黑站步行約 3 分鐘", WARM)], SE(50), stroke=2, glow=10, shadow=0.8)
segs = [
    dict(src=VidSrcF(K[0], 0.0, 0, (1.0, 1.05)), beats=6, fx=(fx_hook9, (H1, H2, TAG)), path=K[0], ss=0.0),
    dict(src=VidSrcF(K[1], 0.4, 0, (1.0, 1.04)), beats=6, fx=(fx_marquee9, (strip, gold("中目黒店"), title("ONIBUS COFFEE", 104))), path=K[1], ss=0.4),
    # 烘焙點心在畫面下方，字改放上方空處（不遮主體優先）
    dict(src=VidSrcF(K[2], 0.15, 0, (1.0, 1.05)), beats=4, fx=blk(None, "櫃台擺滿烘焙點心", None, 100, 430), path=K[2], ss=0.15),
    dict(src=VidSrcF(K[3], 0.25, 0, (1.0, 1.05)), beats=4, fx=blk(None, "也賣咖啡豆和沖煮器具", None, 88), path=K[3], ss=0.25),
    # 冰咖啡在畫面中下方，招牌字卡放在上方窗景
    dict(src=VidSrcF(K[4], 1.0, 0, (1.0, 1.04)), beats=8, fx=(fx_signature9, (title("看著電車喝咖啡", 100), gold("姐夫嚴選・東京中目黑", 46), 520)), path=K[4], ss=1.0, hardin=True),
    dict(src=ImgSrc(D + "p_coffee.jpg", 0, (1.0, 1.06)), beats=5, fx=(fx_closing9, (gold("姐夫嚴選・東京中目黑"), title("必點冰咖啡"), None, 1570)), path=None),
]
info = dict(y0=560, name=title("ONIBUS COFFEE", 100), tagline=gold("中目黒店", 46), rows=[
    (lab("地址"), [val("東京都目黑區上目黑 2-14-1")]),
    (lab("交通"), [val("中目黑站步行約 3 分鐘")]),
    (lab("營業"), [val("9:00～18:00")]),
    (lab("必點"), [val("冰咖啡")]),
])
raw = D + "onibus_v9raw.mp4"
snaps = [0.0, 5.0, 9.0, 12.0, 14.5, 17.5, 21.0, 24.0, 26.5] if len(sys.argv) > 1 else ()
MAIN, _ = render(segs, info, raw, snaps, end_dur=0.2)
sig_t0 = [g for g in segs if g.get("hardin")][0]["t0"]
print(MAIN, finish(raw, MAIN, os.path.join(os.environ.get("OUT_DIR", "."), "姐夫探店_ONIBUS_COFFEE_中目黒_v9.mp4"), sig_t0))
