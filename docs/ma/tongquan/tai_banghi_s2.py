#!/usr/bin/env python3
"""Tải bản ghi để sàng lọc từ Semantic Scholar Graph API (paper/search/bulk, không khóa).
Lý do dùng nguồn thứ hai: ngày 3/12/2026 hạn mức miễn phí theo ngày của OpenAlex (dùng chung theo địa chỉ IP)
hết khi đang tải bản ghi, nên OpenAlex chỉ cho phần đếm theo năm (dem_theo_nam.csv).
Chạy: python3 tai_banghi_s2.py  -> raw/s2_<PP>.json, banghi_s2.csv, truyvan_log_s2.txt
"""
import csv, json, time, os, urllib.parse, urllib.request, datetime
UA = {"User-Agent": "biblio-count/1.0"}
BASE = "https://api.semanticscholar.org/graph/v1/paper/search/bulk"
VN = '(Vietnam | Vietnamese | "Viet Nam")'
PP = {
 "RCT": '("randomized controlled trial" | "randomised controlled trial" | "field experiment" | "randomized experiment" | "randomized evaluation")',
 "DiD": '("difference-in-differences" | "difference-in-difference" | "difference in differences" | "double difference")',
 "RDD": '"regression discontinuity"',
 "PSM": '"propensity score matching"',
 "SCM": '"synthetic control"',
 "IV":  '("instrumental variable" | "instrumental variables")',
}
LINHVUC = "Economics,Business,Political Science,Sociology,Education"   # tham số fieldsOfStudy của API
FIELDS = "title,year,venue,externalIds,publicationTypes,s2FieldsOfStudy,citationCount,authors,abstract"
log = open("truyvan_log_s2.txt", "w", encoding="utf-8")
log.write(f"Ngay truy van (UTC): {datetime.datetime.now(datetime.UTC).isoformat()}\n")
def get(params):
    url = BASE + "?" + urllib.parse.urlencode(params); log.write(url + "\n")
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return json.load(r)
        except Exception as e:
            err = e; time.sleep(5 + 5 * k)
    raise err
recs = {}
for ten, q in PP.items():
    fn = f"raw/s2_{ten}.json"
    if os.path.exists(fn):
        data = json.load(open(fn, encoding="utf-8"))
    else:
        data, tok = [], None
        while True:
            p = {"query": f"{q} + {VN}", "year": "2000-2025", "fieldsOfStudy": LINHVUC, "fields": FIELDS}
            if tok: p["token"] = tok
            d = get(p); data += d.get("data", []); tok = d.get("token")
            log.write(f"  -> {ten}: tong {d.get('total')}, da tai {len(data)}\n"); time.sleep(2)
            if not tok: break
        json.dump(data, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
    for x in data:
        r = recs.setdefault(x["paperId"], {"pp": set(), "x": x}); r["pp"].add(ten)
with open("banghi_s2.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["s2_id", "phuong_phap", "nam", "loai", "trich_dan", "doi", "tieu_de", "nguon", "tac_gia", "linh_vuc_s2", "tom_tat"])
    for i, r in sorted(recs.items(), key=lambda t: (t[1]["x"].get("year") or 0, t[0])):
        x = r["x"]
        w.writerow([i, "+".join(sorted(r["pp"])), x.get("year"), "/".join(x.get("publicationTypes") or []), x.get("citationCount"),
                    (x.get("externalIds") or {}).get("DOI", ""), x.get("title") or "", x.get("venue") or "",
                    "; ".join(a["name"] for a in (x.get("authors") or [])[:8]),
                    ",".join(sorted({f["category"] for f in (x.get("s2FieldsOfStudy") or [])})), (x.get("abstract") or "").replace("\n", " ")])
log.write(f"So ban ghi duy nhat: {len(recs)}\n"); log.close(); print("xong", len(recs))
