"""Tạo bảng markdown (Bảng 8 của báo cáo, mục 5.3.2) từ ketqua_tomtat.csv. Chạy: python tao_bang.py

Tên kịch bản trong bảng do script này in ra (ví dụ "K1. Mọi giả định đều đúng") được rút
ngắn thành mã kịch bản (K1, K2...) khi đưa vào Bảng 8; mô tả kịch bản nằm ở Bảng 7.
(Sửa chú thích ngày 3/12/2026 theo phiếu chấm góc C, lỗi 12.)
"""
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
t = pd.read_csv(os.path.join(HERE, "ketqua_tomtat.csv"))
vn = lambda x, k=2: f"{x:.{k}f}".replace(".", ",").replace("-", "−")
def sua(x):
    s = vn(x); return "0,00" if s in ("−0,00",) else s
ten = {"K1": "K1. Mọi giả định đều đúng", "K2": "K2. Chọn theo biến không quan sát được, cố định",
       "K3a": "K3a. Xu hướng lệch theo biến quan sát được", "K3b": "K3b. Xu hướng lệch theo biến không quan sát được",
       "K4a": "K4a. Thao túng quanh ngưỡng", "K4b": "K4b. Tác động lớn dần khi xa ngưỡng",
       "K5": "K5. Chọn đúng lúc kết quả xuống thấp tạm thời"}
pp = ["Tho", "PSM", "DiD", "PSM-DiD", "RDD"]
print("| Kịch bản | So sánh thô | PSM | DiD | PSM-DiD | RDD |"); print("|:---|:---:|:---:|:---:|:---:|:---:|")
for kb in ten:
    o = [ten[kb]]
    for p in pp:
        r = t[(t.kichban == kb) & (t.pp == p)].iloc[0]
        o.append(f"{sua(r.do_chech)} / {vn(r.rmse)} / {vn(100*r.ty_le_phu,1)}%")
    print("| " + " | ".join(o) + " |")
print(); print(t[["kichban","pp","do_dai_ktc"]].pivot(index="kichban", columns="pp", values="do_dai_ktc").round(3))
