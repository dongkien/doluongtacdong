"""Kiểm tra phụ cho mục 5.3.2 của ND05: sau khi ghép, X1 và X2 có cân bằng như nhau ở K1 và K2 không.
Dùng lại quá trình sinh dữ liệu và cách ghép của mophong_nd05.py; in chênh lệch chuẩn hóa bình quân
(trị tuyệt đối) trước và sau ghép qua 200 lần lặp. Chạy: python kiem_can_bang.py"""
import numpy as np, statsmodels.api as sm
from mophong_nd05 import sinh_du_lieu, gan_nhat, KICHBAN, SEED

def smd(a, b):
    return (a.mean() - b.mean()) / np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)

for kb in ("K1", "K2"):
    rng = np.random.default_rng(SEED + 1)
    truoc, sau = [], []
    for _ in range(200):
        g = sinh_du_lieu(rng, **KICHBAN[kb]); d = g["d"]
        X = np.column_stack([g["x1"], g["x2"]]); Z = sm.add_constant(X)
        lp = Z @ sm.Logit(d, Z).fit(disp=0).params
        t = d == 1; cidx = np.where(~t)[0]; cs = cidx[np.argsort(lp[cidx])]; lps = lp[cs]
        tidx = np.where(t & (lp <= lps[-1]) & (lp >= lps[0]))[0]
        m = cs[gan_nhat(lps, lp[tidx])]
        truoc.append([abs(smd(X[t, j], X[~t, j])) for j in range(2)])
        sau.append([abs(smd(X[tidx, j], X[m, j])) for j in range(2)])
    print(kb, "truoc ghep (X1, X2):", np.round(np.mean(truoc, 0), 3), "| sau ghep:", np.round(np.mean(sau, 0), 3))
