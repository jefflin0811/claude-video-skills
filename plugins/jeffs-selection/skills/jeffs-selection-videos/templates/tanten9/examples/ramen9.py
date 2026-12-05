# 姐夫探店｜らぁ麺はやし田 中目黒店 — v9 版型
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from tanten9 import *
D = os.environ.get("SRC_DIR", "./素材/") + "/"  # 素材資料夾; V = D + "v.mp4"
H1 = hookline([("中目黑站走路 ", (255, 255, 255)), ("30 秒", YEL)], 96)
H2 = hookline([("らぁ麺", (255, 255, 255)), ("はやし田", YEL)], 112)
strip = text_img([("地址  ", GOLD), ("東京都目黑區上目黑 3-4-15（中目黑高架下）", WARM), ("　　　交通  ", GOLD), ("中目黑站步行約 30 秒", WARM)], SE(50), stroke=2, glow=10, shadow=0.8)
segs = [
    dict(src=VidSrcF(V, 19.9, 0, (1.0, 1.05)), beats=6, fx=(fx_hook9, (H1, H2, TAG)), path=V, ss=19.9),
    dict(src=ImgSrc(D + "p_store.jpg", 0, (1.0, 1.08)), beats=6, fx=(fx_marquee9, (strip, gold("中目黒店"), title("らぁ麺はやし田", 108))), path=None),
    dict(src=ImgSrc(D + "p_poster.jpg", 0, (1.0, 1.04), fit="contain", focus=(0.5, 0.02)), beats=4, fx=blk(None, "開店五週年活動", "12/5、12/6 特別價格營業", 104, 1540), path=None),
    dict(src=VidSrcF(V, 0.0, 0, (1.05, 1.10), fy=0.9), beats=4, fx=blk(None, "醬油拉麵", "特製醬油醬汁，清爽帶甜"), path=V, ss=0.0),
    dict(src=VidSrcF(V, 4.0, 0, (1.0, 1.04)), beats=8, fx=(fx_signature9, (title("鴨與大山雞的湯頭", 96), gold("姐夫嚴選・東京中目黑", 46), 1470)), path=V, ss=4.0, hardin=True),
    dict(src=VidSrcF(V, 12.0, 0, (1.0, 1.05)), beats=4, fx=blk(None, "大片叉燒"), path=V, ss=12.0),
    dict(src=VidSrcF(V, 15.8, 0, (1.0, 1.05)), beats=6, fx=blk(None, "全粒粉低加水細麵", "香氣足、有嚼勁", 100), path=V, ss=15.8),
    dict(src=ImgSrc(D + "p_jeff.jpg", 0, (1.0, 1.06)), beats=5, fx=(fx_closing9, (gold("姐夫嚴選・東京中目黑"), title("必點醬油拉麵"), None)), path=None),
]
info = dict(y0=520, name=title("らぁ麺はやし田", 104), tagline=gold("中目黒店", 46), rows=[
    (lab("地址"), [val("東京都目黑區上目黑 3-4-15"), val("（中目黑高架下）")]),
    (lab("交通"), [val("中目黑站步行約 30 秒")]),
    (lab("營業"), [val("11:00～23:00")]),
    (lab("必點"), [val("醬油拉麵")]),
])
raw = D + "hayashida_v9raw.mp4"
snaps = [0.0, 5.0, 9.0, 11.5, 14.0, 18.0, 22.5, 26.0, 29.5, 32.5, 35.0] if len(sys.argv) > 1 else ()
MAIN, _ = render(segs, info, raw, snaps, end_dur=0.2)
sig_t0 = [g for g in segs if g.get("hardin")][0]["t0"]
print(MAIN, finish(raw, MAIN, os.path.join(os.environ.get("OUT_DIR", "."), "姐夫探店_らぁ麺はやし田_中目黒_v9.mp4"), sig_t0))
