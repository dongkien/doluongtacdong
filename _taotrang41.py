"""Sinh danhsach41.qmd từ dulieu/danhsach41.csv. Chạy: python3 _taotrang41.py"""
import csv, collections, re
R = list(csv.DictReader(open("dulieu/danhsach41.csv", encoding="utf-8")))
nhom = collections.OrderedDict()
for r in sorted(R, key=lambda r: (r["linh_vuc"], int(r["stt"]))):
    nhom.setdefault(r["linh_vuc"], []).append(r)
out = ["---", 'title: "Danh sách 41 nghiên cứu về Việt Nam"', 'subtitle: "Các nghiên cứu được tổng hợp ở mục 4.2 của sách"', "---", "",
       "Chương 4 của sách tổng hợp định tính 41 nghiên cứu đánh giá tác động của chính sách, chương trình và dự án ở Việt Nam. "
       "Trong số đó, 33 nghiên cứu đến từ quá trình tìm kiếm trên hai cơ sở dữ liệu mở (OpenAlex và Semantic Scholar); "
       "8 nghiên cứu còn lại do nhóm tác giả đã biết từ trước hoặc tìm được qua tài liệu tham khảo của các bài đã đọc. "
       "Cách tìm kiếm, sàng lọc và các giới hạn của danh sách được trình bày ở mục 4.1 của sách; mã và dữ liệu sàng lọc có ở trang "
       "[Mã và dữ liệu](ma.qmd).", "",
       "Mỗi mục dưới đây ghi lại đúng những gì sách viết về nghiên cứu ấy. Ô nào sách không nêu thì để trống. "
       "Bảng đầy đủ dạng CSV: [danhsach41.csv](dulieu/danhsach41.csv).", ""]
for lv, rs in nhom.items():
    so, ten = lv.split(" ", 1)
    out += [f"## {ten} ({len(rs)} nghiên cứu)", ""]
    for r in rs:
        out.append(f"**{r['trich_dan']}**\n")
        for nhan, k in [("Chính sách được đánh giá", "chinh_sach"), ("Thiết kế", "thiet_ke"), ("Dữ liệu", "du_lieu"), ("Kết quả chính", "ket_qua_chinh")]:
            if r[k].strip():
                out.append(f"- {nhan}: {r[k].strip()}")
        out.append(f"- Tài liệu: {r['tai_lieu_day_du'].strip()}")
        out.append("")
open("danhsach41.qmd", "w", encoding="utf-8").write("\n".join(out))
print(len(R), "nghiên cứu,", len(nhom), "lĩnh vực")
