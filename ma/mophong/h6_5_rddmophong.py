"""Hình 6.5. Đồ thị điểm theo biến chạy và tần suất biến chạy quanh ngưỡng, một lần lặp của mô phỏng ở mục 6.5.3.
Quá trình sinh dữ liệu chép nguyên hàm sinh_du_lieu của mophong_nd05.py cùng thư mục
(N = 2.000, ngưỡng S <= −0,5, tác động thật 2, hạt giống 20261203, SeedSequence.spawn như hàm main với 5.000 lần lặp).
Lần lặp được vẽ: lần thứ nhất (lan = 0) của K1 và K4a. Kiểm khớp với ketqua_tunglan.csv.gz cùng thư mục:
tỷ lệ được can thiệp 0,3560 (K1) và 0,4020 (K4a), tỷ lệ hộ khai lại điểm 0,0280 (K4a); ước lượng rdrobust của
lần lặp ấy là 2,07 (K1) và 2,89 (K4a), kiểm định mật độ p = 0,59 (K1) và 6,5e-9 (K4a).
Điểm: trung bình kết quả kỳ sau trong từng ô rộng 0,1 của S; đường: hồi quy tuyến tính riêng mỗi bên ngưỡng
trên các quan sát cách ngưỡng không quá 1. Cột: số hộ trong từng ô rộng 0,05 của S.
Chạy: python3 h6_5_rddmophong.py  (cần numpy, pandas, matplotlib; ghi h6_5_rddmophong.png cạnh tệp này)
"""
import numpy as np
from sachfig import *

N, C, TAU, SEED, R = 2000, -0.5, 2.0, 20261203, 5000
KB = {"K1": dict(gamma=0.0, theta_x=0.0, theta_a=0.0, thaotung=False, kappa=0.0),
      "K4a": dict(gamma=0.0, theta_x=0.0, theta_a=0.0, thaotung=True, kappa=0.0)}
VITRI = {"K1": 0, "K4a": 4}     # thứ tự của kịch bản trong KICHBAN của mophong_nd05.py


def sinh_du_lieu(rng, gamma, theta_x, theta_a, thaotung, kappa):
    x1 = rng.standard_normal(N); x2 = rng.standard_normal(N)
    a = rng.standard_normal(N)
    v = rng.standard_normal(N)
    s = 0.8 * x1 + 0.5 * x2 + gamma * a + v
    mani = np.zeros(N, bool)
    if thaotung:
        ungvien = (s > C) & (s <= C + 0.3) & (a > 0.3)
        mani = ungvien & (rng.random(N) < 0.7)
        s = np.where(mani, C - rng.random(N) * 0.1, s)
    d = (s <= C).astype(float)
    e0 = rng.standard_normal(N); e1 = rng.standard_normal(N)
    y_pre = 10 + 1.0 * x1 + 0.5 * x2 + 0.3 * x1**2 + a + e0
    y0_post = 10 + 1.0 + 1.0 * x1 + 0.5 * x2 + 0.3 * x1**2 + a + theta_x * x1 + theta_a * a + e1
    tau_i = TAU + kappa * np.clip(C - s, 0, None)
    return dict(s=s, d=d, y_post=y0_post + d * tau_i, mani=mani)


LAN = 0  # lần lặp được vẽ (0 đến R - 1); đổi để vẽ lần lặp khác
con = np.random.SeedSequence(SEED).spawn(6 * R)
fig, axs = figure(h=10.5, nrows=2, ncols=2, sharex=True, gridspec_kw=dict(height_ratios=[1.6, 1], hspace=0.12, wspace=0.28))
ten = {"K1": "K1. Không có thao túng", "K4a": "K4a. Có thao túng quanh ngưỡng"}
for j, kb in enumerate(["K1", "K4a"]):
    g = sinh_du_lieu(np.random.default_rng(con[VITRI[kb] * R + LAN]), **KB[kb])
    s, y, d = g["s"], g["y_post"], g["d"]
    print(kb, "tỷ lệ can thiệp", round(d.mean(), 4), "tỷ lệ khai lại", round(g["mani"].mean(), 4))
    ax = axs[0, j]
    bins = np.arange(C - 1.5, C + 1.5001, 0.1)
    for lo, hi in zip(bins[:-1], bins[1:]):
        m = (s > lo) & (s <= hi)
        if m.sum() >= 5:
            ben = hi <= C + 1e-9
            ax.plot((lo + hi) / 2, y[m].mean(), marker="o", ms=3.6, ls="none",
                    mfc=K if ben else "white", mec=K, mew=0.8, zorder=3)
    for ben in (True, False):
        m = (s <= C) & (s >= C - 1) if ben else (s > C) & (s <= C + 1)
        b = np.polyfit(s[m], y[m], 1)
        xx = np.array([C - 1, C]) if ben else np.array([C, C + 1])
        ax.plot(xx, np.polyval(b, xx), color=K if ben else D, lw=1.1, ls="-" if ben else "--", zorder=2)
    ax.axvline(C, color=M, lw=0.8, ls=":", zorder=1)
    ax.set_title(ten[kb], fontsize=9, loc="left")
    ax.set_ylim(9.5, 15.5)
    if j == 0:
        ax.set_ylabel("Kết quả kỳ sau\n(trung bình theo khoảng điểm)")
    ax.text(C - 0.05, 15.3, "Được hỗ trợ", ha="right", va="top", fontsize=8.5, color=D, style="italic")
    ax.text(C + 0.05, 15.3, "Không được hỗ trợ", ha="left", va="top", fontsize=8.5, color=D, style="italic")
    ax2 = axs[1, j]
    hb = np.arange(C - 1.5, C + 1.5001, 0.05)
    cnt, _ = np.histogram(s, bins=hb)
    ax2.bar(hb[:-1] + 0.025, cnt, width=0.05, color=[D if x < C else L for x in hb[:-1]], edgecolor="white", lw=0.3)
    ax2.axvline(C, color=M, lw=0.8, ls=":")
    ax2.set_ylim(0, 65)
    if j == 0:
        ax2.set_ylabel("Số hộ trong khoảng điểm")
    ax2.set_xlabel("Điểm xét duyệt S (ngưỡng −0,5)")
    xt = [-2, -1, 0, 1]
    ax2.set_xticks(xt)
    ax2.set_xticklabels([vn(v, 0) if v != 0 else "0" for v in xt])
    ax2.set_xlim(C - 1.55, C + 1.55)
save(fig, "h6_5_rddmophong")

# Các con số ghi dưới Hình 6.5: ước lượng RDD (rdrobust) và giá trị p của kiểm định nhị thức về mật độ (hàm kiem_mat_do của mophong_nd05.py)
# của chính lần lặp được vẽ, đọc từ ketqua_tunglan.csv.gz do mophong_nd05.py ghi.
import os
import pandas as pd
_kq = pd.read_csv(os.path.join(OUT, "ketqua_tunglan.csv.gz"))
for _kb in ("K1", "K4a"):
    _r = _kq[(_kq.kichban == _kb) & (_kq.lan == LAN) & (_kq.pp == "RDD")].iloc[0]
    print(f"{_kb}: ước lượng RDD = {_r.est:.2f}".replace(".", ","),
          f"| p kiểm định mật độ = {_r.p_matdo:.4f}".replace(".", ","))
