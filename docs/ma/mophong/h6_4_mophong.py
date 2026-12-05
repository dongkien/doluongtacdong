"""Hình 6.4 của sách. Phân phối sai số ước lượng theo kịch bản và phương pháp.
Dữ liệu: ketqua_tunglan.csv.gz cùng thư mục (1.000 lần lặp mỗi kịch bản, do mophong_nd05.py sinh), cùng nguồn với Bảng 6.8;
trung bình sai số khớp cột thiên lệch của Bảng 6.8. Sai số = ước lượng - ATT thật; thanh mảnh: phân vị 2,5 tới 97,5; thanh đậm: phân vị 25 tới 75; điểm: trung bình sai số.
Chạy: python3 h6_4_mophong.py  (cần numpy, pandas, matplotlib; ghi h6_4_mophong.png cạnh tệp này)
"""
import os
import numpy as np
import pandas as pd
from sachfig import *

SRC = os.path.join(OUT, "ketqua_tunglan.csv.gz")
df = pd.read_csv(SRC)
df["sai"] = df.est - df.att
ten = {"K1": "K1. Mọi giả định\nđều đúng", "K2": "K2. Chọn theo biến không\nquan sát được, cố định",
       "K3a": "K3a. Xu hướng lệch theo\nbiến quan sát được", "K3b": "K3b. Xu hướng lệch theo\nbiến không quan sát được",
       "K4a": "K4a. Thao túng\nquanh ngưỡng", "K4b": "K4b. Tác động lớn dần\nkhi xa ngưỡng"}
pp = ["Tho", "PSM", "DiD", "PSM-DiD", "RDD"]
nhan = ["So sánh thô", "PSM", "DiD", "PSM-DiD", "RDD"]
mk = ["o", "s", "^", "D", "v"]
fc = ["white", K, "white", L, K]          # điểm rỗng / đặc xen kẽ để phân biệt phương pháp
ms = [4.6, 4.0, 4.8, 3.8, 4.8]

fig, axs = figure(h=13.2, nrows=3, ncols=2, sharex=True, sharey=True)
for ax, kb in zip(axs.ravel(), ten):
    for i, p in enumerate(pp):
        z = df[(df.kichban == kb) & (df.pp == p)].sai.values
        lo, q1, me, q3, hi = np.percentile(z, [2.5, 25, 50, 75, 97.5])
        y = len(pp) - 1 - i
        ax.plot([lo, hi], [y, y], color=D, lw=0.8, solid_capstyle="butt", zorder=2)
        ax.plot([q1, q3], [y, y], color=M, lw=4.2, solid_capstyle="butt", zorder=3)
        ax.plot(z.mean(), y, marker=mk[i], ms=ms[i], mfc=fc[i], mec=K, mew=0.9, ls="none", zorder=5)
    ax.axvline(0, color=K, lw=0.7, ls="--", zorder=1)
    ax.set_yticks(range(len(pp)))
    ax.set_yticklabels(nhan[::-1])
    ax.set_title(ten[kb], fontsize=8.5, loc="left", linespacing=1.15, pad=4)
    ax.set_xlim(-2.6, 1.6)
    ax.set_ylim(-0.6, 4.6)
    ax.set_xticks([-2, -1, 0, 1])
    ax.set_xticklabels([vn(v, 0) for v in [-2, -1, 0, 1]])
    ax.grid(axis="x", color=XL, lw=0.5)
    ax.tick_params(axis="y", length=0)
for ax in axs[-1]:
    ax.set_xlabel("Ước lượng trừ ATT thật")
fig.subplots_adjust(hspace=0.55, wspace=0.08)
save(fig, "h6_4_mophong")
