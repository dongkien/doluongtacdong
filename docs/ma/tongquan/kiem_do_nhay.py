"""Hai phép kiểm trên kết quả tìm kiếm Semantic Scholar (không gọi API, chỉ đọc banghi_s2.csv và sangloc_ketqua.csv).
(1) Trong 41 nghiên cứu về Việt Nam được tổng hợp ở Mục 4, bao nhiêu bài có mặt trong danh sách 168 ứng viên
    (bản đăng tạp chí, hoặc chỉ bản làm việc của chính bài đó) và bao nhiêu bài phải bổ sung từ ngoài.
(2) Phép thử độ nhạy: 20 nghiên cứu về Việt Nam đăng tạp chí quốc tế, thuộc loại được dẫn nhiều, do nhóm nghiên cứu
    chọn theo hiểu biết chuyên gia (danh sách MOC dưới đây); chuỗi tìm kiếm bắt được bao nhiêu bản đăng tạp chí.
Chạy từ thư mục thumuc: python3 kiem_do_nhay.py > kiem_do_nhay.txt"""
import csv, re
csv.field_size_limit(10**9)
K = list(csv.DictReader(open('sangloc_ketqua.csv', encoding='utf-8')))
doi = {(r['doi'] or '').lower(): r for r in K if r['doi']}
# 41 nghiên cứu tổng hợp: (nhãn, DOI bản tạp chí hoặc bản dẫn trong danh mục, DOI bản làm việc nếu biết)
TH = [
 ('Trần Hoàng Minh 2025', '10.59276/jelb.2025.11.3051', ''), ('Baccini et al. 2019', '10.1016/j.jinteco.2019.02.004', ''),
 ('Bulte et al. 2017; Bulte & Lensink 2019', '10.1287/mnsc.2016.2472', ''), ('Yoon et al. 2021', '10.1371/journal.pone.0259000', ''),
 ('Cuong 2008', '10.1111/j.1746-1049.2008.00061.x', ''), ('Cuong 2017', '10.1002/jid.2920', ''),
 ('Cuong et al. 2015', '10.1016/j.qref.2014.09.010', ''), ('Dang Do & NaRanong 2019', '10.3390/su11154165', ''),
 ('Dang et al. 2022a', '10.2139/ssrn.4114534', ''), ('Dang et al. 2022b', '10.1016/j.worlddev.2022.106022', '10.1596/1813-9450-8856'),
 ('Do & Iyer 2008', '10.1086/533549', '10.1596/1813-9450-3120'), ('Fukase 2013', '10.1016/j.worlddev.2012.05.035', ''),
 ('Higuchi et al. 2015', '10.1016/j.jebo.2015.10.009', ''), ('Phuong Huu & Bui 2024', '10.1016/j.socscimed.2024.117357', ''),
 ('Khiem et al. 2020', '10.1016/j.eap.2020.03.001', ''), ('Kim et al. 2018', '10.1111/twec.12658', ''),
 ('Le et al. 2025', '10.1016/j.worlddev.2024.106810', ''), ('Le & Tran 2024', '10.1002/pop4.400', ''),
 ('Le & Pham 2025', '10.1080/13545701.2025.2589120', ''), ('Malesky et al. 2014', '10.1017/s0003055413000580', ''),
 ('Malesky et al. 2023', '10.1017/s0003055422000879', ''), ('Malesky & Taussig 2019', '10.1017/s0003055418000849', ''),
 ('Malesky et al. 2022', '10.1108/frep-02-2022-0006', ''), ('Malesky et al. 2012', '10.1017/s0003055412000408', ''),
 ('McCaig 2011', '10.1016/j.jinteco.2011.05.007', ''), ('McCaig & Pavcnik 2018', '10.1257/aer.20141096', ''),
 ('Mu & van de Walle 2011', '10.1080/00220381003599436', '10.1596/1813-9450-4340'), ('Nguyen 2013', '10.1111/ecot.12022', ''),
 ('Nguyen & Phung 2024', '10.1016/j.jhealeco.2024.102916', ''), ('Nguyen & Wang 2013', '10.1002/hpm.2114', ''),
 ('Nguyen et al. 2021', '10.1177/21582440211040774', ''), ('Palmer et al. 2015', '10.1016/j.socscimed.2014.08.012', ''),
 ('Pham 2019', '10.17310/ntj.2019.3.04', ''), ('Pham et al. 2023', '10.1017/s1355770x22000146', ''),
 ('Sun 2024', '', '10.2139/ssrn.4106802'), ('Todd et al. 2021', '10.1086/715169', ''),
 ('Vu et al. 2020', '10.1016/j.worlddev.2020.105062', ''), ('Vu & Yamada 2023', '10.1111/1468-0106.12432', ''),
 ('Wagstaff 2010', '10.1002/hec.1466', ''), ('Wagstaff & Pradhan 2005', '10.1596/1813-9450-3563', ''),
 ('Wagstaff et al. 2016', '10.1002/hec.3293', ''),
]
TIEUDE = {'Dang et al. 2022a': 'escuela nueva', 'Vu & Yamada 2023': 'impacts of enterprise zones'}
def tim(nhan, d1, d2):
    """Trả về 'TC' nếu bản dẫn có trong bản ghi, 'WP' nếu chỉ có bản làm việc, '' nếu không có."""
    r = doi.get(d1.lower()) if d1 else None
    if r is None and nhan in TIEUDE:
        r = next((x for x in K if TIEUDE[nhan] in x['tieu_de'].lower()), None)
    if r is not None: return 'TC', r
    r = doi.get(d2.lower()) if d2 else None
    return ('WP', r) if r is not None else ('', None)
# Wagstaff (2007, WPS 4134) khác phương pháp và kết luận với Wagstaff (2010) nên tính là hai nghiên cứu.
# Bản đăng của Mu & van de Walle (2011) có trong 805 bản ghi nhưng mang mã E4 (trùng); bản được giữ trong 168 là bản làm việc.
print('(1) 41 nghien cuu tong hop o Muc 4')
c = {'TC': 0, 'WP': 0, '': 0}
for nhan, d1, d2 in TH:
    k, r = tim(nhan, d1, d2); c[k] += 1
    print(f"  {nhan:42s} {k or 'KHONG CO':8s} {(r or {}).get('quyet_dinh', ''):4s} {(r or {}).get('phuong_phap', '')}")
print(f"  Tong {len(TH)}: co ban dan trong ban ghi {c['TC']}; chi co ban lam viec {c['WP']}; bo sung tu ngoai {c['']}")
d2_mu = doi.get('10.1596/1813-9450-4340')
print(f"  Trong 168: {c['TC'] + c['WP']} nghien cuu, trong do {c['WP'] + 1} chi vao bang ban lam viec (ke ca Mu & van de Walle, ban lam viec: {(d2_mu or {}).get('quyet_dinh', '')})")
MOC = ['McCaig 2011', 'McCaig & Pavcnik 2018', 'Baccini et al. 2019', 'Fukase 2013', 'Malesky et al. 2012', 'Malesky et al. 2014',
       'Malesky & Taussig 2019', 'Malesky et al. 2023', 'Todd et al. 2021', 'Wagstaff 2010', 'Wagstaff et al. 2016', 'Palmer et al. 2015',
       'Do & Iyer 2008', 'Mu & van de Walle 2011', 'Bulte et al. 2017; Bulte & Lensink 2019', 'Higuchi et al. 2015', 'Nguyen & Phung 2024', 'Dang et al. 2022b',
       'Cuong 2008', 'Cuong et al. 2015']
print('(2) Phep thu do nhay tren 20 nghien cuu moc')
c = {'TC': 0, 'WP': 0, '': 0}
for nhan in MOC:
    d1, d2 = next((a, b) for n, a, b in TH if n == nhan)
    k, r = tim(nhan, d1, d2); c[k] += 1
    print(f"  {nhan:42s} {k or 'KHONG CO'}")
print(f"  Tong {len(MOC)}: bat duoc ban tap chi {c['TC']}; chi bat duoc ban lam viec {c['WP']}; bo sot {c['']}")
