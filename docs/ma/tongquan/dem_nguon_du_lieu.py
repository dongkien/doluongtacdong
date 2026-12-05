"""Đếm nguồn dữ liệu được nêu trong tiêu đề/tóm tắt của 168 ứng viên giữ lại sau sàng lọc.
Chỉ đếm được ở các bản ghi có tóm tắt trong Semantic Scholar. Chạy: python3 dem_nguon_du_lieu.py"""
import csv, re
csv.field_size_limit(10**9)
b = {x['tieu_de'].strip().lower(): x for x in csv.DictReader(open('banghi_s2.csv', encoding='utf-8'))}
keep = [x for x in csv.DictReader(open('sangloc_ketqua.csv', encoding='utf-8')) if x['quyet_dinh'] == 'GIU']
pats = {
 'VHLSS/VLSS': r'VHLSS|VLSS|Living Standards?\s+(Measurement\s+)?Surveys?',
 'VARHS': r'VARHS|Access to Resources',
 'Dieu tra/tong dieu tra doanh nghiep, SME': r'Enterprise\s+(Census|Survey)|SME survey|Small and Medium\s+(Scale\s+)?Enterprises?|census firm|firm-level panel',
 'Dieu tra lao dong viec lam': r'Labou?r Force Surveys?',
 'Tong dieu tra dan so': r'Population and Housing Census|Population Census',
 'PAPI/PCI': r'\bPAPI\b|\bPCI\b',
 'Doanh nghiep niem yet, bao cao tai chinh': r'listed (firms|companies)|financial statements|stock exchange',
 'Khao sat rieng cua tac gia': r'survey(ing|ed)?\s+(of\s+)?\d+|\d[\d,\.]*\s+(households|farmers|firms|respondents|farms)|we conducted',
}
n = 0; c = {k: 0 for k in pats}; none = 0
for x in keep:
    a = (b.get(x['tieu_de'].strip().lower()) or {}).get('tom_tat') or ''
    if not a: continue
    n += 1; hit = False
    for k, p in pats.items():
        if re.search(p, a, re.I): c[k] += 1; hit = True
    none += (not hit)
print('So ung vien co tom tat:', n)
for k, v in c.items(): print(f'{k}: {v}')
print('Khong neu nguon nao trong cac nhom tren:', none)

# Đếm số tóm tắt của bài DiD/PSM có nhắc tới một phép kiểm tra giả định
m = 0; hits = []
for x in keep:
    a = (b.get(x['tieu_de'].strip().lower()) or {}).get('tom_tat') or ''
    if not a or not re.search('DiD|PSM', x['phuong_phap']): continue
    m += 1
    if re.search(r'placebo|parallel trend|pre-trend|event.study|common support|balanc|sensitivity|Rosenbaum', a, re.I):
        hits.append((x['nam'], x['tieu_de'][:60]))
print('Ung vien DiD/PSM co tom tat:', m, '| co nhac phep kiem tra gia dinh:', len(hits))
for h in hits: print('  ', h)

# Đếm số tóm tắt nhắc tới nghiên cứu sự kiện và tới ước lượng cho can thiệp nhiều thời điểm (bổ sung khi đọc nguội 3/12/2026)
ev = []; st = []
for x in keep:
    a = (b.get(x['tieu_de'].strip().lower()) or {}).get('tom_tat') or ''
    if re.search(r'event.stud', a, re.I): ev.append((x['nam'], x['tieu_de'][:60]))
    if re.search(r'stagger|callaway|sun and abraham|goodman-bacon|chaisemartin|heterogeneity-robust', a, re.I): st.append((x['nam'], x['tieu_de'][:60]))
print('Tom tat nhac toi nghien cuu su kien (event study):', len(ev))
for h in ev: print('  ', h)
print('Tom tat nhac toi trien khai so le hoac uoc luong DiD moi:', len(st))
for h in st: print('  ', h)

# Dò hồ sơ hành chính (bổ sung khi sửa theo hội đồng 3/12/2026): thuế, hải quan, bảo hiểm xã hội, đăng ký, hồ sơ chương trình, tổng điều tra
adm = []
for x in keep:
    a = (b.get(x['tieu_de'].strip().lower()) or {}).get('tom_tat') or ''
    if a and re.search(r'administrative (data|records?)|tax (records?|data|returns?)|customs (data|records?)|social insurance (data|records?)|regist(ry|er) data|program(me)? records?|\bcensus', a, re.I):
        adm.append((x['nam'], x['tieu_de'][:70]))
print('Tom tat khop tu khoa ho so hanh chinh hoac tong dieu tra:', len(adm))
for h in adm: print('  ', h)
