"""Kiểm tra phụ cho mục 6.5.3: phép thử "tác động giả" lên kết quả kỳ trước (mục 6.1.2) có phát hiện
được vi phạm giả định độc lập có điều kiện của ghép cặp ở K2 hay không.
Dùng lại quá trình sinh dữ liệu và đúng cách ghép của mophong_nd05.py (ghép 1 láng giềng gần nhất theo
điểm xu hướng tính từ X1, X2; phương sai Abadie-Imbens), nhưng lấy Y_trước làm biến kết quả. Y_trước
không được dùng làm biến ghép, và can thiệp chưa diễn ra nên tác động thật lên nó bằng 0.
In: "tác động giả" bình quân, độ lệch chuẩn qua các lần lặp và tỷ lệ lần lặp bác bỏ giả thuyết
tác động bằng 0 ở mức 5%.
Chạy: python kiem_ketqua_truoc.py [so_lan_lap]   (mặc định 5000)"""
import sys, numpy as np
from mophong_nd05 import sinh_du_lieu, uoc_luong_psm, KICHBAN, SEED

R = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
for kb in KICHBAN:
    rng = np.random.default_rng(SEED + 2)
    est, bacbo = [], []
    for _ in range(R):
        g = sinh_du_lieu(rng, **KICHBAN[kb]); d = g["d"]
        X = np.column_stack([g["x1"], g["x2"]])
        e, se, _ = uoc_luong_psm(g["y_pre"], d, X)
        est.append(e); bacbo.append(abs(e / se) > 1.96)
    print(f"{kb}: tac dong gia binh quan {np.mean(est):.3f} (do lech chuan {np.std(est):.3f}); "
          f"ty le bac bo o muc 5%: {np.mean(bacbo):.3f}")
