"""Rút ngẫu nhiên 50 bản ghi bị loại tự động theo mã E5 để đọc lại tiêu đề (sửa theo hội đồng 3/12/2026).
Chạy: python3 kiem_E5_mau50.py. Nhận định của người đọc ghi ở kiem_E5_mau50.txt."""
import csv, random
e5 = [x for x in csv.DictReader(open('sangloc_ketqua.csv', encoding='utf-8')) if x['quyet_dinh'] == 'E5']
random.seed(20261203)
for i, x in enumerate(random.sample(e5, 50), 1): print(i, x['nam'], x['tieu_de'][:120])
print('Tong so ban ghi E5:', len(e5))
