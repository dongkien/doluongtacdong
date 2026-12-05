"""Số liệu minh họa của nhóm nghiên cứu cho Báo cáo nội dung 3.
(1) Tác động tối thiểu phát hiện được (MDE) theo cỡ mẫu, kiểu phân bổ và dữ liệu nền.
(2) Giá trị kỳ vọng của một đánh giá so với chi phí của nó.
Chạy: python3 tinh_minh_hoa.py  -> in bảng, lưu figures/mde.png
"""
from math import sqrt
from statistics import NormalDist
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

z = NormalDist().inv_cdf
M = z(0.975) + z(0.80)          # mức ý nghĩa 5% hai phía, lực kiểm định 80%

def mde(n_cum, m, rho, r2, p=0.5):
    """MDE tính bằng độ lệch chuẩn của biến kết quả.
    n_cum: số cụm (m=1 thì là số cá thể); m: số cá thể mỗi cụm; rho: tương quan nội cụm;
    r2: phần phương sai mà dữ liệu nền giải thích; p: tỷ lệ vào nhóm can thiệp."""
    deff = 1 + (m - 1) * rho
    return M * sqrt(deff * (1 - r2) / (p * (1 - p) * n_cum * m))

print(f"Hệ số M = {M:.3f}")
print("Kịch bản | số cụm | cá thể/cụm | tổng mẫu | rho | R2 | MDE (độ lệch chuẩn)")
rows = [
    ("A. Bốc thăm cá thể, không có dữ liệu nền", 2000, 1, 0.0, 0.0),
    ("B. Bốc thăm cá thể, có dữ liệu nền", 2000, 1, 0.0, 0.5),
    ("C. Bốc thăm theo xã, 100 xã x 20 hộ, không dữ liệu nền", 100, 20, 0.10, 0.0),
    ("D. Bốc thăm theo xã, 100 xã x 20 hộ, có dữ liệu nền", 100, 20, 0.10, 0.5),
    ("E. Bốc thăm theo xã, 50 xã x 40 hộ, có dữ liệu nền", 50, 40, 0.10, 0.5),
    ("F. Bốc thăm theo xã, 200 xã x 10 hộ, có dữ liệu nền", 200, 10, 0.10, 0.5),
]
for ten, j, m, rho, r2 in rows:
    print(f"{ten} | {j} | {m} | {j*m} | {rho} | {r2} | {mde(j, m, rho, r2):.3f}")

# Hình: MDE theo số cụm
fig, ax = plt.subplots(figsize=(6.3, 3.6), dpi=200)
js = list(range(20, 301, 5))
for (rho, r2, ls, lab) in [(0.10, 0.0, "-", "Không có dữ liệu nền (R² = 0)"),
                           (0.10, 0.5, "--", "Có dữ liệu nền (R² = 0,5)"),
                           (0.02, 0.5, ":", "Có dữ liệu nền, tương quan nội cụm 0,02")]:
    ax.plot(js, [mde(j, 20, rho, r2) for j in js], ls, lw=2, label=lab)
ax.set_xlabel("Số xã trong mẫu (mỗi xã 20 hộ, chia đều hai nhóm)", fontsize=10)
ax.set_ylabel("Tác động tối thiểu phát hiện được\n(độ lệch chuẩn)", fontsize=10)
ax.tick_params(labelsize=10); ax.grid(alpha=0.3); ax.set_ylim(0, 0.6)
ax.legend(fontsize=10, frameon=False)
fig.tight_layout(); fig.savefig(__file__.replace("tinh_minh_hoa.py", "mde.png")); plt.close(fig)

# (2) Giá trị kỳ vọng của đánh giá (tỷ đồng), ví dụ giả định
B = 1000.0      # chi mỗi năm khi mở rộng toàn quốc
T = 5           # số năm vận hành sau quyết định mở rộng
c = 15.0        # chi phí đánh giá
for q in (0.1, 0.2, 0.3):          # xác suất tiên nghiệm can thiệp không có tác động
    for s in (0.8,):               # xác suất đánh giá phát hiện đúng (lực)
        tranh = q * s * B * T      # khoản chi vô ích tránh được, kỳ vọng
        print(f"q={q}: chi tránh được kỳ vọng = {tranh:.0f} tỷ; gấp {tranh/c:.0f} lần chi phí đánh giá {c:.0f} tỷ")
print(f"Ngưỡng hòa vốn: q* = {c/(0.8*B*T):.4f}")
