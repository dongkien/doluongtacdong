# -*- coding: utf-8 -*-
"""Minh họa của nhóm nghiên cứu cho mục 5 (hai ca áp thử).
Chạy: python3 tinh_ap_thu.py. Không dùng số liệu thực; chỉ tính từ tham số giả định
và từ mức hỗ trợ ghi trong văn bản (NĐ 134/2015, NĐ 159/2025, NĐ 07/2021)."""
from math import sqrt
from statistics import NormalDist
z = NormalDist().inv_cdf
M = z(0.975) + z(0.80)

def mde(J, m=1, rho=0.0, r2=0.0, p=0.5):
    return M * sqrt((1 + (m - 1) * rho) * (1 - r2) / (p * (1 - p) * J * m))

print("Ca 1: bốc thăm trong số doanh nghiệp nộp hồ sơ hợp lệ")
for n, r2 in ((400, 0.0), (400, 0.5), (800, 0.5), (1200, 0.5)):
    print(f"  N={n}, R2={r2}: MDE = {mde(n, r2=r2):.3f} độ lệch chuẩn")
# khuyến khích ngẫu nhiên: MDE của tác động lên người tuân thủ = MDE(ITT)/chênh lệch tỷ lệ tham gia
for n, d in ((2000, 0.15), (4000, 0.15), (4000, 0.25)):
    print(f"  Khuyến khích: N={n}, chênh lệch tham gia {d}: MDE(ITT)={mde(n, r2=0.5):.3f}; MDE(LATE)={mde(n, r2=0.5)/d:.3f}")

print("Ca 2: mức hỗ trợ đóng BHXH tự nguyện (đồng/tháng)")
chuan = 1_500_000
dong = 0.22 * chuan
print(f"  Mức đóng thấp nhất = {dong:,.0f}")
for ten, tl in (("NĐ134 hộ nghèo", .30), ("NĐ134 cận nghèo", .25), ("NĐ134 khác", .10),
                ("NĐ159 hộ nghèo", .50), ("NĐ159 cận nghèo", .40), ("NĐ159 DTTS", .30), ("NĐ159 khác", .20)):
    print(f"  {ten}: hỗ trợ {tl*dong:,.0f}; người tham gia tự đóng {dong*(1-tl):,.0f}")
# thử nghiệm theo xã: kết quả nhị phân (tham gia), tỷ lệ nền p0
def mde_pp(J, m, rho, p0):
    return mde(J, m, rho) * sqrt(p0 * (1 - p0)) * 100
for J, m, rho, p0 in ((120, 300, 0.02, 0.03), (200, 300, 0.02, 0.03), (200, 300, 0.05, 0.03), (300, 300, 0.02, 0.03)):
    print(f"  J={J} xã, m={m}, rho={rho}, tỷ lệ nền {p0}: MDE = {mde_pp(J, m, rho, p0):.2f} điểm %")
