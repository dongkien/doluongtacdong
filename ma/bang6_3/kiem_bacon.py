# -*- coding: utf-8 -*-
"""Kiểm độc lập phép phân rã Goodman-Bacon cho Bảng 3 (mục 2.3.2) của Báo cáo nội dung 5.

Lập ngày 3/12/2026 khi sửa báo cáo theo phiếu chấm hội đồng (góc B, lỗi 1).

Cách 1 (file này): tính tay theo Định lý 1 của Goodman-Bacon (2021, Journal of
Econometrics 225(2), 254-277) cho bảng cân bằng:
  - mỗi phép so sánh 2x2 tính bằng hiệu của hiệu các trung bình nhóm trong cửa sổ
    thời gian tương ứng (không chạy hồi quy);
  - trọng số chưa chuẩn hóa:
      đợt k so với nhóm chưa bao giờ can thiệp U:   n_k n_U Dk (1 - Dk)
      đợt sớm k so với đợt muộn l (chưa tới lượt):  n_k n_l (Dk - Dl)(1 - Dk)
      đợt muộn l so với đợt sớm k (đã can thiệp):   n_k n_l Dl (Dk - Dl)
    với Dk là tỷ lệ số năm đợt k ở trạng thái được can thiệp; rồi chuẩn hóa cho tổng bằng 1;
  - hệ số TWFE tính độc lập bằng cách khử hai chiều trung bình (định lý FWL) rồi
    so với tổng có trọng số của các phép so sánh 2x2.
Cách 2: R, gói bacondecomp (kiem_bacon.R). Cách 3: Stata bacondecomp (nhật ký bài giảng
và kiem_bacon.do). Kết quả ba cách ghi ở kiem_bacon_ketqua.txt.

Dữ liệu: mpdta.dta (Callaway & Sant'Anna, 2021), bản lưu ở thư mục bài giảng QLY802.
Chạy: python3 kiem_bacon.py
"""
import itertools
import numpy as np
import pandas as pd

DATA = "mpdta.dta"

m = pd.read_stata(DATA)
m["g"] = m["first_treat"].astype(int)
m["year"] = m["year"].astype(int)
m["D"] = ((m["g"] > 0) & (m["year"] >= m["g"])).astype(float)


def twfe_fwl(df):
    """Hệ số TWFE: khử trung bình theo đơn vị và theo năm (bảng cân bằng)."""
    def demean(v):
        x = df[v]
        return (x - df.groupby("countyreal")[v].transform("mean")
                - df.groupby("year")[v].transform("mean") + x.mean())
    d, y = demean("D"), demean("lemp")
    return float((d * y).sum() / (d * d).sum())


def did_means(df, treat, ctrl, pre, post):
    """Khác biệt kép bằng trung bình: (treat post - pre) - (ctrl post - pre)."""
    mu = df.groupby(["g", "year"])["lemp"].mean()
    def avg(g, yrs):
        return np.mean([mu[(g, t)] for t in yrs])
    return (avg(treat, post) - avg(treat, pre)) - (avg(ctrl, post) - avg(ctrl, pre))


def bacon(df, nhan):
    years = sorted(df["year"].unique())
    T = len(years)
    N = df["countyreal"].nunique()
    n = df.groupby("g")["countyreal"].nunique() / N        # tỷ trọng mẫu
    gs = sorted(g for g in n.index if g > 0)
    Dbar = {g: sum(1 for t in years if t >= g) / T for g in gs}
    rows = []
    if 0 in n.index:
        for k in gs:
            w = n[k] * n[0] * Dbar[k] * (1 - Dbar[k])
            b = did_means(df, k, 0, [t for t in years if t < k], [t for t in years if t >= k])
            rows.append((f"Đợt {k} so với chưa bao giờ can thiệp", "sạch", w, b))
    for k, l in itertools.combinations(gs, 2):           # k sớm, l muộn
        w1 = n[k] * n[l] * (Dbar[k] - Dbar[l]) * (1 - Dbar[k])
        b1 = did_means(df, k, l, [t for t in years if t < k], [t for t in years if k <= t < l])
        rows.append((f"Đợt {k} so với đợt {l} chưa tới lượt", "sạch", w1, b1))
        w2 = n[k] * n[l] * Dbar[l] * (Dbar[k] - Dbar[l])
        b2 = did_means(df, l, k, [t for t in years if k <= t < l], [t for t in years if t >= l])
        rows.append((f"Đợt {l} so với đợt {k} đã can thiệp", "đã can thiệp làm đối chứng", w2, b2))
    o = pd.DataFrame(rows, columns=["so_sanh", "loai", "w", "beta"])
    o["w"] = o["w"] / o["w"].sum()
    tong = float((o["w"] * o["beta"]).sum())
    print(f"\n=== {nhan}: {N} hạt, các đợt {gs}, có nhóm chưa bao giờ can thiệp: {0 in n.index}")
    print(o.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print(f"Tổng có trọng số các 2x2 = {tong:.5f};  TWFE (FWL) = {twfe_fwl(df):.5f}")
    print(f"Tỷ trọng so sánh lấy đợt đã can thiệp làm đối chứng = "
          f"{o.loc[o.loai != 'sạch', 'w'].sum():.4f}")
    return o


if __name__ == "__main__":
    bacon(m, "Toàn bộ 500 hạt")
    bacon(m[m["g"] > 0], "Bỏ 309 hạt chưa bao giờ tăng lương")
