"""Hình 6.4 của sách. Phân phối sai số ước lượng theo kịch bản và phương pháp (bảy kịch bản, thêm K5 ngày 9/12/2026).
Dữ liệu: ketqua_tunglan.csv.gz cùng thư mục (5.000 lần lặp mỗi kịch bản, do mophong_nd05.py sinh), cùng nguồn với Bảng 6.11;
trung bình sai số khớp cột thiên lệch của Bảng 6.11. Sai số = ước lượng - ATT thật; thanh mảnh: phân vị 2,5 tới 97,5; thanh đậm: phân vị 25 tới 75; điểm: trung bình sai số.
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
       "K4a": "K4a. Thao túng\nquanh ngưỡng", "K4b": "K4b. Tác động lớn dần\nkhi xa ngưỡng",
       "K5": "K5. Chọn đúng lúc kết quả\nxuống thấp tạm thời"}
pp = ["Tho", "PSM", "DiD", "PSM-DiD", "RDD"]
nhan = ["So sánh thô", "PSM", "DiD", "PSM-DiD", "RDD"]
mk = ["o", "s", "^", "D", "v"]
fc = ["white", K, "white", L, K]          # điểm rỗng / đặc xen kẽ để phân biệt phương pháp
ms = [4.6, 4.0, 4.8, 3.8, 4.8]

# 7 kịch bản (thêm K5 ngày 9/12/2026): lưới 4 x 2, ô cuối dành cho chú giải cách đọc thanh
fig, axs = figure(h=15.6, nrows=4, ncols=2, sharex=True, sharey=True)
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
fig.subplots_adjust(hspace=0.62, wspace=0.08)
# ô thứ tám: chú giải cách đọc một dòng (vẽ trên trục riêng, không chia trục với các ô khác)
ax8 = axs[-1, -1]; ax8.remove()
lg = fig.add_axes(ax8.get_position()); lg.set_axis_off(); lg.set_xlim(0, 10); lg.set_ylim(0, 10)
lg.plot([0.6, 4.6], [7.2, 7.2], color=D, lw=0.8, solid_capstyle="butt")
lg.plot([1.8, 3.4], [7.2, 7.2], color=M, lw=4.2, solid_capstyle="butt")
lg.plot(2.5, 7.2, marker="o", ms=4.6, mfc="white", mec=K, mew=0.9, ls="none")
lg.text(5.1, 7.2, "Cách đọc một dòng", va="center", fontsize=8.5)
lg.text(0.6, 4.9, "Điểm: trung bình sai số\nThanh đậm: 50% số lần lặp ở giữa\nThanh mảnh: 95% số lần lặp ở giữa",
        va="top", fontsize=8.5, linespacing=1.35)
for ax in axs[-1, :1]:
    ax.set_xlabel("Ước lượng trừ ATT thật")
axs[-2, -1].set_xlabel("Ước lượng trừ ATT thật")
axs[-2, -1].xaxis.set_tick_params(labelbottom=True)
save(fig, "h6_4_mophong")
