"""Kiểm tra phụ cho mục 5.3.2 của ND05: sau khi ghép, X1 và X2 có cân bằng như nhau ở K1 và K2 không.
Dùng lại quá trình sinh dữ liệu và cách ghép của mophong_nd05.py; in chênh lệch chuẩn hóa bình quân
(trị tuyệt đối) trước và sau ghép qua 200 lần lặp. Mẫu số của chênh lệch chuẩn hóa là căn bậc hai của
trung bình cộng hai phương sai tính trên mẫu TRƯỚC khi ghép (nhóm được can thiệp và nhóm so sánh đầy đủ),
dùng chung cho cả phép so trước và sau ghép, đúng định nghĩa ở mục 6.4.2 (Rosenbaum & Rubin, 1985).
Chạy: python kiem_can_bang.py"""
import numpy as np, statsmodels.api as sm
from mophong_nd05 import sinh_du_lieu, gan_nhat, KICHBAN, SEED

def smd(a, b, mau_so):
    """Chênh lệch chuẩn hóa; mau_so lấy từ phương sai hai nhóm trước ghép."""
    return (a.mean() - b.mean()) / mau_so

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
        ms = np.sqrt((X[t].var(0, ddof=1) + X[~t].var(0, ddof=1)) / 2)
        truoc.append([abs(smd(X[t, j], X[~t, j], ms[j])) for j in range(2)])
        sau.append([abs(smd(X[tidx, j], X[m, j], ms[j])) for j in range(2)])
    print(kb, "truoc ghep (X1, X2):", np.round(np.mean(truoc, 0), 3), "| sau ghep:", np.round(np.mean(sau, 0), 3))
