"""Mô phỏng Monte Carlo của Báo cáo nội dung 5 (CTNC Đánh giá tác động, FTU).

So sánh bốn cách ước lượng trên CÙNG một quá trình sinh dữ liệu có tác động thật đã biết:
so sánh thô, ghép cặp điểm xu hướng (PSM), khác biệt kép (DiD), hồi quy gián đoạn (RDD),
kèm ghép cặp kết hợp khác biệt kép (PSM-DiD) để tham khảo.

Chạy:  python mophong_nd05.py [so_lan_lap]   (mặc định 5000 lần lặp mỗi kịch bản; sách dùng 5000)
Cần:   numpy, scipy, pandas, statsmodels, rdrobust (bản Python của Calonico, Cattaneo, Titiunik)
Kết quả: ketqua_tomtat.csv, ketqua_tunglan.csv.gz, ketqua_bang.md trong cùng thư mục.
"""
import sys, os, time, warnings
import numpy as np, pandas as pd
import statsmodels.api as sm
from scipy import stats
from multiprocessing import Pool
warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
N = 2000          # số đơn vị (hộ) mỗi lần lặp, quan sát ở hai kỳ
C = -0.5          # ngưỡng: được can thiệp khi điểm S <= C
TAU = 2.0         # tác động thật (hằng số, trừ kịch bản K4b)
SEED = 20261203

KICHBAN = {
    # gamma: A (không quan sát, cố định) có vào điểm S hay không
    # theta_x: xu hướng của Y(0) phụ thuộc X1 (quan sát được)
    # theta_a: xu hướng của Y(0) phụ thuộc A (không quan sát được)
    # thaotung: có sắp xếp quanh ngưỡng; kappa: tác động tăng theo khoảng cách dưới ngưỡng
    # eta: hệ số của cú sốc tạm thời kỳ trước (e0, chính là eta_0 trong sách) trong điểm S;
    #      eta > 0 nghĩa là hộ được xét duyệt ngay sau một năm xấu (hồi quy về trung bình). Thêm 9/12/2026.
    "K1":  dict(gamma=0.0, theta_x=0.0, theta_a=0.0, thaotung=False, kappa=0.0, eta=0.0),
    "K2":  dict(gamma=0.8, theta_x=0.0, theta_a=0.0, thaotung=False, kappa=0.0, eta=0.0),
    "K3a": dict(gamma=0.0, theta_x=0.5, theta_a=0.0, thaotung=False, kappa=0.0, eta=0.0),
    "K3b": dict(gamma=0.8, theta_x=0.0, theta_a=0.5, thaotung=False, kappa=0.0, eta=0.0),
    "K4a": dict(gamma=0.0, theta_x=0.0, theta_a=0.0, thaotung=True,  kappa=0.0, eta=0.0),
    "K4b": dict(gamma=0.0, theta_x=0.0, theta_a=0.0, thaotung=False, kappa=1.0, eta=0.0),
    "K5":  dict(gamma=0.0, theta_x=0.0, theta_a=0.0, thaotung=False, kappa=0.0, eta=0.8),
}

def sinh_du_lieu(rng, gamma, theta_x, theta_a, thaotung, kappa, eta=0.0):
    x1 = rng.standard_normal(N); x2 = rng.standard_normal(N)
    a = rng.standard_normal(N)               # đặc điểm không quan sát, cố định theo thời gian
    v = rng.standard_normal(N)               # nhiễu trong điểm xét duyệt
    s = 0.8 * x1 + 0.5 * x2 + gamma * a + v  # điểm xét duyệt (biến chạy)
    mani = np.zeros(N, bool)
    if thaotung:
        # hộ ở ngay trên ngưỡng (không đủ điều kiện) và có A cao khai lại điểm xuống ngay dưới ngưỡng
        ungvien = (s > C) & (s <= C + 0.3) & (a > 0.3)
        mani = ungvien & (rng.random(N) < 0.7)
        s = np.where(mani, C - rng.random(N) * 0.1, s)
    # e0 (cú sốc tạm thời kỳ trước) và e1 rút cùng thứ tự như bản trước 9/12/2026, nên các kịch bản
    # có eta = 0 cho đúng số cũ với cùng hạt giống
    e0 = rng.standard_normal(N); e1 = rng.standard_normal(N)
    if eta != 0.0:
        s = s + eta * e0                     # K5: điểm xét duyệt chấm ngay sau kỳ trước, nhận cú sốc e0
    d = (s <= C).astype(float)
    y_pre = 10 + 1.0 * x1 + 0.5 * x2 + 0.3 * x1**2 + a + e0
    y0_post = 10 + 1.0 + 1.0 * x1 + 0.5 * x2 + 0.3 * x1**2 + a + theta_x * x1 + theta_a * a + e1
    tau_i = TAU + kappa * np.clip(C - s, 0, None)
    y_post = y0_post + d * tau_i
    return dict(x1=x1, x2=x2, s=s, d=d, y_pre=y_pre, y_post=y_post, tau_i=tau_i, mani=mani)

def uoc_luong_tho(y, d):
    y1, y0 = y[d == 1], y[d == 0]
    est = y1.mean() - y0.mean()
    se = np.sqrt(y1.var(ddof=1) / len(y1) + y0.var(ddof=1) / len(y0))
    return est, se

def gan_nhat(gia_tri_sap, x):
    """chỉ số phần tử gần x nhất trong mảng đã sắp xếp"""
    j = np.searchsorted(gia_tri_sap, x)
    j = np.clip(j, 1, len(gia_tri_sap) - 1)
    trai = gia_tri_sap[j - 1]; phai = gia_tri_sap[j]
    return np.where(np.abs(x - trai) <= np.abs(phai - x), j - 1, j)

def uoc_luong_psm(y, d, X):
    """ATT bằng ghép 1 láng giềng gần nhất có hoàn lại trên logit của điểm xu hướng.
    Phương sai kiểu Abadie và Imbens (2006), chưa hiệu chỉnh việc điểm xu hướng là ước lượng."""
    Z = sm.add_constant(X)
    lp = Z @ sm.Logit(d, Z).fit(disp=0).params
    t = d == 1; cidx = np.where(~t)[0]
    order = np.argsort(lp[cidx]); cs = cidx[order]; lps = lp[cs]
    giu = t & (lp <= lps[-1]) & (lp >= lps[0])       # vùng hỗ trợ chung
    tidx = np.where(giu)[0]
    m = cs[gan_nhat(lps, lp[tidx])]
    hieu = y[tidx] - y[m]
    att = hieu.mean(); n1 = len(tidx)
    K = np.bincount(m, minlength=len(y)).astype(float)
    # phương sai có điều kiện của nhóm đối chứng: ghép mỗi đối chứng với đối chứng gần nhất khác
    pos = np.arange(len(cs))
    dl = np.full(len(cs), np.inf); dr = np.full(len(cs), np.inf)
    dl[1:] = lps[1:] - lps[:-1]; dr[:-1] = lps[1:] - lps[:-1]
    ke = np.where(dl <= dr, pos - 1, pos + 1)
    sig2 = np.zeros(len(y)); sig2[cs] = 0.5 * (y[cs] - y[cs[ke]])**2
    var = (np.sum((hieu - att)**2) + np.sum((K**2 - K) * sig2)) / n1**2
    return att, np.sqrt(var), n1 / t.sum()

def uoc_luong_rdd(y, s):
    from rdrobust import rdrobust
    x = -(s - C)                                    # đổi dấu để bên phải ngưỡng là nhóm can thiệp
    r = rdrobust(y=y, x=x, c=0, p=1, kernel="triangular", bwselect="mserd")
    est = float(r.coef.iloc[0, 0])                  # ước lượng địa phương tuyến tính thông thường
    lo, hi = float(r.ci.iloc[2, 0]), float(r.ci.iloc[2, 1])   # khoảng tin cậy vững, hiệu chỉnh chệch
    h = float(r.bws.iloc[0, 0]); nh = int(np.sum(np.abs(x) <= h))
    return est, lo, hi, h, nh

def kiem_mat_do(s, w=0.15):
    """kiểm định nhị thức đơn giản: số quan sát trong [C-w, C] so với (C, C+w]"""
    nl = int(np.sum((s <= C) & (s > C - w))); nr = int(np.sum((s > C) & (s <= C + w)))
    return stats.binomtest(nl, nl + nr, 0.5).pvalue

def mot_lan(args):
    kb, r, seedseq = args
    rng = np.random.default_rng(seedseq)
    g = sinh_du_lieu(rng, **KICHBAN[kb])
    d = g["d"]; X = np.column_stack([g["x1"], g["x2"]]); dy = g["y_post"] - g["y_pre"]
    att = g["tau_i"][d == 1].mean()
    out = []
    def ghi(pp, est, lo, hi, **kw):
        out.append(dict(kichban=kb, lan=r, pp=pp, est=est, lo=lo, hi=hi, att=att, **kw))
    e, se = uoc_luong_tho(g["y_post"], d); ghi("Tho", e, e - 1.96 * se, e + 1.96 * se)
    e, se, sup = uoc_luong_psm(g["y_post"], d, X); ghi("PSM", e, e - 1.96 * se, e + 1.96 * se, hotro=sup)
    e, se = uoc_luong_tho(dy, d); ghi("DiD", e, e - 1.96 * se, e + 1.96 * se)
    e, se, sup = uoc_luong_psm(dy, d, X); ghi("PSM-DiD", e, e - 1.96 * se, e + 1.96 * se, hotro=sup)
    e, lo, hi, h, nh = uoc_luong_rdd(g["y_post"], g["s"])
    ghi("RDD", e, lo, hi, h=h, nh=nh, p_matdo=kiem_mat_do(g["s"]), tyle_ct=d.mean(), tyle_thaotung=g["mani"].mean())
    return out

def main():
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    t0 = time.time()
    ss = np.random.SeedSequence(SEED)
    con = ss.spawn(len(KICHBAN) * R)
    viec = [(kb, r, con[i * R + r]) for i, kb in enumerate(KICHBAN) for r in range(R)]
    with Pool(min(16, os.cpu_count())) as p:
        kq = p.map(mot_lan, viec, chunksize=20)
    df = pd.DataFrame([x for l in kq for x in l])
    df.to_csv(os.path.join(HERE, "ketqua_tunglan.csv.gz"), index=False)
    df["sai"] = df.est - df.att
    df["phu"] = ((df.lo <= df.att) & (df.att <= df.hi)).astype(float)
    df["dai"] = df.hi - df.lo
    tt = df.groupby(["kichban", "pp"], sort=False).agg(
        att_that=("att", "mean"), tb_uocluong=("est", "mean"), do_chech=("sai", "mean"),
        do_lech_chuan=("est", "std"), rmse=("sai", lambda z: np.sqrt(np.mean(z**2))),
        ty_le_phu=("phu", "mean"), do_dai_ktc=("dai", "mean"), so_lan=("est", "size")).reset_index()
    # riêng RDD: so với tác động tại ngưỡng (= TAU ở mọi kịch bản)
    rd = df[df.pp == "RDD"].copy()
    rd["sai_c"] = rd.est - TAU; rd["phu_c"] = ((rd.lo <= TAU) & (TAU <= rd.hi)).astype(float)
    phu = rd.groupby("kichban", sort=False).agg(
        chech_tai_nguong=("sai_c", "mean"), rmse_tai_nguong=("sai_c", lambda z: np.sqrt(np.mean(z**2))),
        phu_tai_nguong=("phu_c", "mean"), bang_thong=("h", "mean"), n_trong_bang_thong=("nh", "mean"),
        bac_bo_mat_do_5pt=("p_matdo", lambda z: np.mean(z < 0.05)), ty_le_can_thiep=("tyle_ct", "mean"),
        ty_le_thao_tung=("tyle_thaotung", "mean")).reset_index()
    hotro = df[df.pp == "PSM"].groupby("kichban", sort=False).hotro.mean().rename("psm_ty_le_trong_ho_tro").reset_index()
    phu = phu.merge(hotro, on="kichban")
    tt.to_csv(os.path.join(HERE, "ketqua_tomtat.csv"), index=False, float_format="%.4f")
    phu.to_csv(os.path.join(HERE, "ketqua_rdd_phu.csv"), index=False, float_format="%.4f")
    with open(os.path.join(HERE, "ketqua_bang.md"), "w", encoding="utf-8") as f:
        f.write(f"# Kết quả mô phỏng ND05 (N={N}, {R} lần lặp mỗi kịch bản, hạt giống {SEED})\n\n")
        f.write(tt.to_string(index=False, float_format=lambda z: f"{z:.3f}")); f.write("\n\n")
        f.write(phu.to_string(index=False, float_format=lambda z: f"{z:.3f}")); f.write("\n")
        f.write(f"\nThời gian chạy: {time.time() - t0:.0f} giây\n")
    print(open(os.path.join(HERE, "ketqua_bang.md"), encoding="utf-8").read())

if __name__ == "__main__":
    main()
