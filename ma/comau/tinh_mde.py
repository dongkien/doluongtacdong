"""Tính tác động nhỏ nhất phát hiện được (MDE) cho thử nghiệm theo cụm: Bảng 5.2, Hình 5.1 và các con số ở mục 5.2.2, 5.2.5 của sách.
Công thức: MDE = (z_{1-a/2} + z_{1-k}) * sigma * sqrt(Deff / (N * p * (1-p))),
           Deff = 1 + (m - 1) * rho, N = J * m.
Chạy: python3 tinh_mde.py  (in bảng số ra màn hình, ghi mde_socum.png cạnh tệp này).
Phần E cần scipy (phân vị t); các phần khác chỉ cần thư viện chuẩn và matplotlib.
"""
from math import sqrt, ceil
from statistics import NormalDist
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

Z = NormalDist().inv_cdf(0.975) + NormalDist().inv_cdf(0.80)   # 1,96 + 0,84 = 2,80

def deff(m, rho):
    return 1 + (m - 1) * rho

def mde(J, m, rho, p=0.5, r2=0.0, c=1.0):
    """MDE theo đơn vị độ lệch chuẩn. r2: phần phương sai do biến nền giải thích;
    c: chênh lệch tỷ lệ nhận can thiệp giữa hai nhánh (tuân thủ)."""
    N = J * m
    return Z * sqrt(deff(m, rho) * (1 - r2) / (N * p * (1 - p))) / c

def so_cum(target, m, rho, p=0.5, r2=0.0, c=1.0):
    return ceil((Z / (target * c)) ** 2 * deff(m, rho) * (1 - r2) / (m * p * (1 - p)))

def vn(x, k=2):
    return f"{x:.{k}f}".replace(".", ",")

print("Z =", vn(Z, 3))
print("\nA. Kiểm lại thiết kế Duflo, Dupas và Kremer (2011): J=121, N=5.795, rho=0,166")
m = 5795 / 121
print("  m =", vn(m, 1), "| Deff =", vn(deff(m, 0.166), 1), "| N hiệu dụng =", round(5795 / deff(m, 0.166)),
      "| MDE =", vn(mde(121, m, 0.166)))
print("  gấp đôi số trường (242):", vn(mde(242, m, 0.166)), "| gấp đôi số học sinh mỗi trường:", vn(mde(121, 2 * m, 0.166)))

print("\nB. Tình huống giả định: hỗ trợ chuyển đổi số cho doanh nghiệp nhỏ, 40 xã x 25 doanh nghiệp = 1.000")
for ten, J, mm, rho in [("Bốc thăm doanh nghiệp (không lan tỏa)", 1000, 1, 0.0),
                        ("Bốc thăm xã, rho=0,05", 40, 25, 0.05),
                        ("Bốc thăm xã, rho=0,10", 40, 25, 0.10),
                        ("Bốc thăm xã, rho=0,20", 40, 25, 0.20)]:
    print(f"  {ten}: Deff={vn(deff(mm, rho), 1)}; N hiệu dụng={round(J * mm / deff(mm, rho))}; MDE={vn(mde(J, mm, rho))}")
print("  Bốc thăm xã, rho=0,10, có biến nền R2=0,5:", vn(mde(40, 25, 0.10, r2=0.5)))
print("  Bốc thăm xã, rho=0,10, chỉ 50% doanh nghiệp được mời tham gia (c=0,5): MDE của tác động lên người tham gia =",
      vn(mde(40, 25, 0.10, c=0.5)))

print("\nC. Số xã cần để MDE = 0,20 độ lệch chuẩn (p = 0,5)")
print("  m\\rho      0,05   0,10   0,20")
for mm in (10, 25, 50):
    print(f"  m={mm:<3}     ", "   ".join(f"{so_cum(0.20, mm, r):>4}" for r in (0.05, 0.10, 0.20)))
print("  m=25, rho=0,10, R2=0,5:", so_cum(0.20, 25, 0.10, r2=0.5), "| tuân thủ 50%:", so_cum(0.20, 25, 0.10, c=0.5))

print("\nD. Dương tính giả khi kiểm định K giả thuyết độc lập ở mức 5% (xác suất có ít nhất một kết quả dương tính giả)")
for K in (5, 10, 20):
    print(f"  K={K}: {vn((1 - 0.95 ** K) * 100, 0)}%")

print("\nE. Phân vị t khi số cụm ít (mục 5.2.2 và 5.2.5): thay 1,96 + 0,84 bằng t_{0,975} + t_{0,80} với J - 2 bậc tự do")
from scipy.stats import t as student_t
def Zt(J):
    df = J - 2
    return student_t.ppf(0.975, df) + student_t.ppf(0.80, df)
z40 = Zt(40)
print("  40 xã (38 bậc tự do): hệ số =", vn(z40), "thay cho", vn(Z), "| tăng", vn((z40 / Z - 1) * 100, 1) + "%",
      "| MDE bốc thăm xã, rho=0,10:", vn(mde(40, 25, 0.10)), "->", vn(mde(40, 25, 0.10) * z40 / Z))
z34 = Zt(34)
print("  34 tỉnh, 500 quan sát mỗi tỉnh (32 bậc tự do): hệ số =", vn(z34),
      "| MDE rho=0,05:", vn(mde(34, 500, 0.05) * z34 / Z), "| rho=0,10:", vn(mde(34, 500, 0.10) * z34 / Z),
      "| 2.000 quan sát mỗi tỉnh, rho=0,10:", vn(mde(34, 2000, 0.10) * z34 / Z))

# Hình 5.1
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
fig, ax = plt.subplots(figsize=(16 / 2.54, 9.5 / 2.54))
Js = list(range(10, 201, 2))
for rho, ls, col in [(0.05, "-", "#0E2C54"), (0.10, "--", "#9B1B1E"), (0.20, "-.", "#4B5563")]:
    ax.plot(Js, [mde(J, 25, rho) for J in Js], ls, color=col, lw=2, label=f"ρ = {vn(rho)}")
ax.axhline(0.20, color="#6B7280", lw=1, ls=":")
ax.text(196, 0.215, "MDE = 0,20", ha="right", fontsize=10, color="#374151")
ax.plot([40], [mde(40, 25, 0.10)], "o", color="#9B1B1E", ms=7)
ax.annotate("40 xã, ρ = 0,10:\nMDE = " + vn(mde(40, 25, 0.10)), xy=(40, mde(40, 25, 0.10)),
            xytext=(62, 0.47), fontsize=10, arrowprops=dict(arrowstyle="->", color="#374151"))
ax.set_xlabel("Số cụm (xã) được bốc thăm, mỗi cụm 25 doanh nghiệp")
ax.set_ylabel("MDE (độ lệch chuẩn)")
ax.set_ylim(0, 0.8); ax.set_xlim(10, 200)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: vn(v, 1)))
ax.grid(alpha=0.3); ax.legend(title="Tương quan nội cụm", frameon=False)
fig.tight_layout()
import os
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mde_socum.png"), dpi=200)
