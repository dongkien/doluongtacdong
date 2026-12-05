* Kiem doc lap phep phan ra Goodman-Bacon cho Bang 3 (muc 2.3.2), Bao cao noi dung 5. Lap 3/12/2026.
* Cach 3: Stata bacondecomp. Ghi chu: o mau con khong co nhom chua bao gio can thiep,
* ban in cua bacondecomp chi co 3 dong va tong co trong so (-0,0114) KHONG bang he so TWFE (-0,0102);
* vi vay bao cao lay trong so theo cong thuc Goodman-Bacon (2021), xem kiem_bacon.py va kiem_bacon.R.
use "mpdta.dta", clear
gen D = first_treat > 0 & year >= first_treat
xtset countyreal year
bacondecomp lemp D, ddetail
matrix A = e(sumdd)
mata: A = st_matrix("A"); printf("Toan bo: tong co trong so = %9.5f\n", sum(A[.,1]:*A[.,2]))
drop if first_treat == 0
reg lemp D i.countyreal i.year
bacondecomp lemp D, ddetail
matrix B = e(sumdd)
mata: B = st_matrix("B"); printf("Mau con: tong co trong so = %9.5f\n", sum(B[.,1]:*B[.,2]))
