"""Ví dụ số minh họa của nhóm nghiên cứu (Báo cáo nội dung 1): 10 hộ, biết đủ hai kết quả tiềm năng.
Chạy: python3 figures/vidu_10ho.py  -> in các tham số và vẽ figures/phanbo_210.png
"""
from itertools import combinations
from fractions import Fraction as F
import statistics as st

Y0 = [4, 4, 5, 5, 6, 6, 7, 8, 8, 9]
Y1 = [5, 6, 6, 7, 8, 9, 11, 11, 13, 13]
D  = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1]          # tự chọn: hộ 7-10 tham gia
X  = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]          # chủ hộ học hết THPT
TYPE = ["N", "N", "N", "N", "C", "C", "C", "C", "A", "A"]  # kịch bản thư mời: N không bao giờ, C tuân thủ, A luôn tham gia
n = len(Y0)
tau = [b - a for a, b in zip(Y0, Y1)]
mean = lambda v: F(sum(v), len(v))
T = [i for i in range(n) if D[i] == 1]; U = [i for i in range(n) if D[i] == 0]
ATE = mean(tau); ATT = mean([tau[i] for i in T]); ATU = mean([tau[i] for i in U])
raw = mean([Y1[i] for i in T]) - mean([Y0[i] for i in U])
sel = mean([Y0[i] for i in T]) - mean([Y0[i] for i in U])
het = F(len(U), n) * (ATT - ATU)
print("tau:", tau)
print("ATE", float(ATE), "ATT", float(ATT), "ATU", float(ATU))
print("So sanh tho", float(raw), "= ATT + thien lech lua chon", float(ATT), "+", float(sel))
print("So sanh tho = ATE + lua chon + khong dong nhat:", float(ATE), float(sel), float(het), "tong", float(ATE + sel + het))
print("CATE X=1", float(mean([tau[i] for i in range(n) if X[i] == 1])), "CATE X=0", float(mean([tau[i] for i in range(n) if X[i] == 0])))
# Thư mời ngẫu nhiên (Z): D(0)=1 chỉ với A; D(1)=1 với A và C
YZ1 = [Y1[i] if TYPE[i] in "AC" else Y0[i] for i in range(n)]
YZ0 = [Y1[i] if TYPE[i] == "A" else Y0[i] for i in range(n)]
ITT = mean([a - b for a, b in zip(YZ1, YZ0)])
FS = F(sum(t == "C" for t in TYPE), n)
print("ITT", float(ITT), "buoc mot", float(FS), "LATE = ITT/FS", float(ITT / FS), "; TB tau nhom tuan thu", float(mean([tau[i] for i in range(n) if TYPE[i] == "C"])))
# Bốc thăm 4 trong 10 hộ: toàn bộ 210 cách
est = []
for c in combinations(range(n), 4):
    c = set(c)
    est.append(float(mean([Y1[i] for i in c]) - mean([Y0[i] for i in range(n) if i not in c])))
print("So cach boc tham", len(est), "TB", round(st.mean(est), 4), "do lech chuan", round(st.pstdev(est), 3), "min", round(min(est), 2), "max", round(max(est), 2))
print("Ty le cach boc tham cho uoc luong >= 7:", sum(e >= 7 - 1e-9 for e in est), "/", len(est))
print("Ty le trong khoang ATE +- 1:", sum(abs(e - 2.7) <= 1 for e in est) / len(est))
# Hình 1.2 (vẽ lại theo khuôn sachfig 4/12/2026; phần tính ở trên giữ nguyên)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sachfig import figure, save, vn, K, D, M, L, XL
import matplotlib.ticker as mt
fig, ax = figure(h=6.6)
# Ước lượng nằm trên lưới 1/12; biên ô đặt ở các bội lẻ của 1/8 để tâm mỗi ô trùng một bội của 0,25
# (cột của giá trị 7,0 nằm giữa vạch 7,0) và không giá trị nào rơi đúng biên ô.
ax.hist(est, bins=[(2 * k - 1) / 8 for k in range(-8, 34)], color=L, edgecolor="white", lw=0.4)
ax.set_ylim(0, 18); ax.set_yticks(range(0, 17, 4))
ax.axvline(2.7, color=K, lw=1.0, ls=(0, (4, 2.5)))
ax.text(2.85, 16.6, "ATE thật = 2,7", fontsize=8.5, va="center")
ax.axvline(7.0, color=K, lw=1.3)
ax.text(6.85, 13.8, "Hộ tự chọn:\nchênh lệch thô = 7,0", fontsize=8.5, ha="right", va="center")
ax.set_xlabel("Chênh lệch thu nhập trung bình giữa 4 hộ trúng thăm\nvà 6 hộ còn lại (triệu đồng/tháng)")
ax.set_ylabel("Số cách bốc thăm")
ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, p: vn(v, 0) if v == int(v) else vn(v, 1)))
fig.tight_layout(pad=0.3)
save(fig, "phanbo_210")
