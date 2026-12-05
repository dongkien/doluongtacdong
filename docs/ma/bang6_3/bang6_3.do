*===============================================================================
* Tái lập Bảng 6.3 (sách "Đo lường tác động của chính sách, chương trình và dự án", mục 6.3)
* Trích Phần B của do-file thực hành Buổi 5, học phần Đánh giá tác động chính sách.
* Dữ liệu: mpdta.dta (đi kèm gói did của Callaway và Sant'Anna 2021), đặt cùng thư mục.
* Gói cần: reghdfe, ftools, csdid, drdid, bacondecomp, did_imputation (ssc install ...)
* Chạy: stata-mp -q -b do bang6_3.do
* Lưu ý: Bảng 6.3 dùng nhóm CHƯA TỚI LƯỢT (notyet) làm đối chứng; dòng theo đợt tính bằng R (bang6_3.R).
*===============================================================================
version 17
clear all
set more off
use mpdta.dta, clear
xtset countyreal year
gen D = (first_treat > 0 & year >= first_treat)
tab first_treat year
di _n "=== TWFE ==="
reghdfe lemp D, absorb(countyreal year) vce(cluster countyreal)
di "TWFE b = " %7.4f _b[D] "  se = " %6.4f _se[D]

* Phân rã Goodman-Bacon
bacondecomp lemp D, ddetail
matrix list e(sumdd)

* Callaway và Sant'Anna (2021).
* LƯU Ý (4/12/2026): csdid bản mới (2.0.3, 30/10/2026) MẶC ĐỊNH dùng nhóm chưa tới lượt
* (not-yet-treated) làm đối chứng. Luôn ghi rõ never hoặc notyet.
* (a) Nhóm chưa tới lượt làm đối chứng (để so sánh, bài tập 4)
csdid lemp, ivar(countyreal) time(year) gvar(first_treat) method(reg) notyet rseed(20261202)
estat simple
* (b) Nhóm chưa bao giờ can thiệp làm đối chứng: ước lượng chính trên slide
csdid lemp, ivar(countyreal) time(year) gvar(first_treat) method(reg) never rseed(20261202)
estat simple
di "CS simple b = " %7.4f r(table)[1,1] "  se = " %6.4f r(table)[2,1]
estat group
estat event
matrix ev = r(table)
* Lưu nghiên cứu sự kiện để vẽ
preserve
    clear
    local k = colsof(ev)
    set obs `k'
    gen str12 ten = ""
    gen b = .
    gen se = .
    local names : colnames ev
    forvalues j = 1/`k' {
        local nm : word `j' of `names'
        replace ten = "`nm'" in `j'
        replace b  = ev[1,`j'] in `j'
        replace se = ev[2,`j'] in `j'
    }
restore

* Borusyak, Jaravel và Spiess (2024): ước lượng quy nạp
gen Ei = first_treat if first_treat > 0
did_imputation lemp countyreal year Ei, autosample
di "BJS b = " %7.4f _b[tau] "  se = " %6.4f _se[tau]
did_imputation lemp countyreal year Ei, horizons(0/3) pretrends(3) autosample

* Nghiên cứu sự kiện TWFE truyền thống (mốc -1), để so với CS
gen rel = year - first_treat if first_treat > 0
forvalues k = 4(-1)2 {
    gen lead`k' = (rel == -`k')
}
forvalues k = 0/3 {
    gen lag`k' = (rel == `k')
}
reghdfe lemp lead4 lead3 lead2 lag0 lag1 lag2 lag3, absorb(countyreal year) vce(cluster countyreal)
preserve
    clear
    set obs 7
    gen str6 ten = ""
    gen b = .
    gen se = .
    local j = 0
    foreach v in lead4 lead3 lead2 lag0 lag1 lag2 lag3 {
        local ++j
        replace ten = "`v'" in `j'
        replace b = _b[`v'] in `j'
        replace se = _se[`v'] in `j'
    }
restore

* Chỉ giữ các hạt CÓ tăng lương tối thiểu (bỏ nhóm chưa bao giờ can thiệp):
* TWFE buộc phải dùng nhóm đã can thiệp làm đối chứng
preserve
    drop if first_treat == 0
    reghdfe lemp D, absorb(countyreal year) vce(cluster countyreal)
    di "CHI_NHOM_CT TWFE b = " %7.4f _b[D] "  se = " %6.4f _se[D]
    bacondecomp lemp D, ddetail
    * LƯU Ý (3/12/2026): ở mẫu này bản in của bacondecomp thiếu thành phần; tính theo công thức Goodman-Bacon (2021)
    * (kiểm bằng gói R bacondecomp), so sánh lấy nhóm đã can thiệp làm đối chứng chiếm 39% trọng số, không phải 11%.
    csdid lemp, ivar(countyreal) time(year) gvar(first_treat) method(reg) notyet rseed(20261202)
    estat simple
    di "CHI_NHOM_CT CS notyet b = " %7.4f r(table)[1,1] "  se = " %6.4f r(table)[2,1]
restore

