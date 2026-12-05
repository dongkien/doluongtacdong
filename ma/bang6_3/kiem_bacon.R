# Kiểm độc lập phép phân rã Goodman-Bacon cho dòng đầu Bảng 6.3 (mục 6.2.3) của sách.
# Cách 2: gói R bacondecomp (Flack & Jee) và fixest cho hệ số TWFE. Lập 3/12/2026.
# Chạy: Rscript kiem_bacon.R
suppressPackageStartupMessages({library(haven); library(bacondecomp); library(fixest)})
m <- read_dta("mpdta.dta")
m <- as.data.frame(m)
m$first_treat <- as.numeric(m$first_treat); m$year <- as.numeric(m$year)
m$D <- as.numeric(m$first_treat > 0 & m$year >= m$first_treat)

chay <- function(df, nhan) {
  cat("\n===", nhan, "\n")
  b <- bacon(lemp ~ D, data = df, id_var = "countyreal", time_var = "year", quietly = TRUE)
  print(b[, c("treated", "untreated", "estimate", "weight", "type")], digits = 4)
  cat(sprintf("Tổng có trọng số = %.5f\n", sum(b$estimate * b$weight)))
  cat(sprintf("TWFE (fixest)     = %.5f\n", coef(feols(lemp ~ D | countyreal + year, data = df))["D"]))
  cat(sprintf("Tỷ trọng 'Later vs Earlier Treated' = %.4f\n",
              sum(b$weight[b$type == "Later vs Earlier Treated"])))
}
chay(m, "Toàn bộ 500 hạt")
chay(m[m$first_treat > 0, ], "Bỏ 309 hạt chưa bao giờ tăng lương")

# Bổ sung (lỗi 2 phiếu góc B): ước lượng Callaway và Sant'Anna, đối chứng chưa tới lượt, gộp kiểu
# "simple" (trung bình các ô sau can thiệp, trọng số theo số hạt của đợt, như estat simple của csdid).
# Ở mẫu 191 hạt chỉ nhận dạng được 4 ô (đợt 2004 năm 2004-2006, đợt 2006 năm 2006); so trên cùng 4 ô.
suppressPackageStartupMessages(library(did))
cs <- function(df, nhan) {
  a <- att_gt("lemp", "year", "countyreal", "first_treat", data = df, control_group = "notyettreated",
              est_method = "reg", bstrap = FALSE, cband = FALSE)
  x <- data.frame(g = a$group, t = a$t, att = a$att); x <- x[x$t >= x$g, ]
  nk <- c("2004" = 20, "2006" = 40, "2007" = 131); x$w <- nk[as.character(x$g)]
  s <- x[(x$g == 2004 & x$t <= 2006) | (x$g == 2006 & x$t == 2006), ]
  cat(sprintf("\n=== CS %s: mọi ô sau can thiệp = %.4f; 4 ô chung = %.4f\n", nhan,
              weighted.mean(x$att, x$w), weighted.mean(s$att, s$w)))
}
cs(m, "500 hạt"); cs(m[m$first_treat > 0, ], "191 hạt")
