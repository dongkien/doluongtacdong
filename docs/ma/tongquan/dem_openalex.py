#!/usr/bin/env python3
"""Đếm thư mục bằng OpenAlex API (không khóa): công trình có "Vietnam"/"Viet Nam" trong tiêu đề hoặc tóm tắt
kết hợp từ khóa phương pháp, 2000-2025. Minh họa của nhóm nghiên cứu, Báo cáo nội dung 2.
Chạy: python3 dem_openalex.py [chi_banghi]  (ghi dem_theo_nam.csv, banghi_kinhte_xahoi.csv, truyvan_log_*.txt)

Ghi chú: API không khóa trả lỗi 401 khi lật trang thứ hai bằng cursor, nên phần tải bản ghi chia theo khoảng năm
để mỗi truy vấn dưới 200 bản ghi. Tham số "chi_banghi" bỏ qua phần đếm (đã có dem_theo_nam.csv).
"""
import csv, json, time, urllib.parse, urllib.request, datetime, sys
UA = {"User-Agent": "biblio-count/1.0"}
BASE = "https://api.openalex.org/works"
VN = '(Vietnam OR "Viet Nam" OR Vietnamese)'
PP = {
 "RCT": '("randomized controlled trial" OR "randomised controlled trial" OR "field experiment" OR "randomized experiment" OR "randomized evaluation")',
 "DiD": '("difference-in-differences" OR "difference-in-difference" OR "double difference")',
 "RDD": '"regression discontinuity"',
 "PSM": '"propensity score matching"',
 "SCM": '("synthetic control")',
 "IV":  '("instrumental variable" OR "instrumental variables")',
}
# Lĩnh vực OpenAlex: 20 = Economics, Econometrics and Finance; 33 = Social Sciences; 14 = Business, Management and Accounting
LINHVUC = "primary_topic.field.id:fields/20|fields/33|fields/14"
NAM = "publication_year:2000-2025"
CHI_BANGHI = len(sys.argv) > 1 and sys.argv[1] == "chi_banghi"
log = open("truyvan_log_banghi.txt" if CHI_BANGHI else "truyvan_log_dem.txt", "w", encoding="utf-8")
log.write(f"Ngay truy van (UTC): {datetime.datetime.utcnow().isoformat()}\n")
def get(params):
    url = BASE + "?" + urllib.parse.urlencode(params)
    log.write(url + "\n")
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except Exception as e:
            time.sleep(3 + 3 * k); err = e
    raise err
def abstract(inv):
    if not inv: return ""
    pos = {}
    for w, ps in inv.items():
        for p in ps: pos[p] = w
    return " ".join(pos[i] for i in sorted(pos))
rows = []
for ten, q in ([] if CHI_BANGHI else list(PP.items()) + [("TatCa_Vietnam", None)]):
    tk = f"title_and_abstract.search:{VN}" + (f" AND {q}" if q else "")
    for nhan, flt in (("moi_linh_vuc", f"{tk},{NAM}"), ("kinhte_xahoi", f"{tk},{NAM},{LINHVUC}")):
        d = get({"filter": flt, "group_by": "publication_year"})
        dem = {int(g["key"]): g["count"] for g in d["group_by"]}
        for y in range(2000, 2026):
            rows.append([ten, nhan, y, dem.get(y, 0)])
        log.write(f"  -> {ten} {nhan}: tong {d['meta']['count']}\n")
        time.sleep(0.3)
if not CHI_BANGHI:
  with open("dem_theo_nam.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["phuong_phap", "pham_vi", "nam", "so_cong_trinh"]); w.writerows(rows)
# Tải bản ghi (kinh tế, kinh doanh, khoa học xã hội) để sàng lọc
recs = {}
KHOANG = ["2000-2015", "2016-2019", "2020-2021", "2022-2023", "2024-2024", "2025-2025"]
for ten, q in PP.items():
    for kh in KHOANG:
        flt = f"title_and_abstract.search:{VN} AND {q},publication_year:{kh},{LINHVUC}"
        d = get({"filter": flt, "per-page": 200,
                 "select": "id,doi,title,publication_year,type,language,cited_by_count,primary_location,authorships,primary_topic,abstract_inverted_index"})
        log.write(f"  -> {ten} {kh}: {d['meta']['count']} ban ghi, tai ve {len(d['results'])}\n")
        assert d["meta"]["count"] <= 200, (ten, kh, d["meta"]["count"])
        for x in d["results"]:
            r = recs.setdefault(x["id"], {"pp": set(), "x": x}); r["pp"].add(ten)
        time.sleep(0.3)
with open("banghi_kinhte_xahoi.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["openalex_id", "phuong_phap", "nam", "loai", "ngon_ngu", "trich_dan", "doi", "tieu_de", "nguon", "tac_gia", "nuoc_tac_gia", "linh_vuc", "chu_de", "tom_tat"])
    for i, r in sorted(recs.items(), key=lambda t: (t[1]["x"]["publication_year"], t[0])):
        x = r["x"]; src = ((x.get("primary_location") or {}).get("source") or {}).get("display_name", "")
        au = "; ".join(a["author"]["display_name"] for a in x["authorships"][:8])
        ct = sorted({c for a in x["authorships"] for c in a.get("countries", [])})
        pt = x.get("primary_topic") or {}
        w.writerow([i.split("/")[-1], "+".join(sorted(r["pp"])), x["publication_year"], x["type"], x.get("language"), x["cited_by_count"],
                    x.get("doi") or "", x.get("title") or "", src, au, ",".join(ct), (pt.get("field") or {}).get("display_name", ""),
                    pt.get("display_name", ""), abstract(x.get("abstract_inverted_index"))])
log.write(f"So ban ghi duy nhat (kinh te, kinh doanh, KHXH): {len(recs)}\n"); log.close()
print("xong", len(recs))
