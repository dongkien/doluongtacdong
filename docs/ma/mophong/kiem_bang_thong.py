# -*- coding: utf-8 -*-
"""Phép thử "đưa về cùng tổng thể" ở tiểu mục 5.4.2 (phiếu chấm góc B, lỗi 6). Lập 3/12/2026.
Kịch bản K4b (tác động tăng theo khoảng cách tới ngưỡng): ước lượng DiD chỉ trên các hộ có
|S - ngưỡng| <= h, với h co dần, so với ATT thật trong cùng băng thông và với tác động tại ngưỡng (2,00).
Dùng hàm sinh dữ liệu của mophong_nd05.py; 500 lần lặp, hạt giống 20261204. Chạy: python3 kiem_bang_thong.py
"""
import numpy as np
from mophong_nd05 import sinh_du_lieu, KICHBAN, C
rng = np.random.default_rng(20261204)
H = (2.0, 0.95, 0.5, 0.25, 0.1)
kq = {h: [] for h in H}
for _ in range(500):
    g = sinh_du_lieu(rng, **KICHBAN["K4b"])
    d, dy = g["d"], g["y_post"] - g["y_pre"]
    for h in H:
        k = np.abs(g["s"] - C) <= h
        kq[h].append((dy[k & (d == 1)].mean() - dy[k & (d == 0)].mean(), g["tau_i"][k & (d == 1)].mean(), k.mean()))
print("bang_thong  DiD_trong_bang_thong  ATT_that_trong_bang_thong  ty_le_mau")
for h in H:
    a = np.array(kq[h]).mean(axis=0)
    print(f"{h:>10}  {a[0]:20.3f}  {a[1]:25.3f}  {a[2]:9.3f}")
