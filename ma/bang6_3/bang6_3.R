# Tái lập Bảng 6.3 (sách "Đo lường tác động của chính sách, chương trình và dự án", mục 6.3).
# Dữ liệu: mpdta, đi kèm gói did của Callaway và Sant'Anna (2021): 500 hạt của Mỹ, 2003-2007.
# Ước lượng chính trong sách tính bằng Stata (bang6_3.do, nhật ký bang6_3_stata.log); tệp này tính lại bằng R.
# Cần: did, fixest, bacondecomp.  Chạy: Rscript bang6_3.R
suppressPackageStartupMessages({library(did); library(fixest); library(bacondecomp)})
data(mpdta)
mpdta$D <- as.integer(mpdta$first.treat > 0 & mpdta$year >= mpdta$first.treat)
f4 <- function(x) formatC(x, format = "f", digits = 4)

bang <- function(d, ten) {
  cat("\n=====", ten, "(", length(unique(d$countyreal)), "hạt ) =====\n")
  tw <- feols(lemp ~ D | countyreal + year, data = d, cluster = ~countyreal)
  cat("TWFE:", f4(coef(tw)), "(", f4(se(tw)), ")\n")
  b <- bacon(lemp ~ D, data = d, id_var = "countyreal", time_var = "year", quietly = TRUE)
  w <- tapply(b$weight, b$type, sum)
  cat("Tỷ trọng so sánh lấy nhóm đã can thiệp làm đối chứng (Later vs Always/Earlier Treated):",
      round(100 * sum(w[grepl("Later vs", names(w))])), "%\n")
  set.seed(20261202)
  a <- att_gt("lemp", "year", "countyreal", "first.treat", data = d, control_group = "notyettreated",
              est_method = "reg", clustervars = "countyreal")
  s <- aggte(a, type = "simple", na.rm = TRUE)
  cat("Callaway-Sant'Anna, gộp các ô sau can thiệp:", f4(s$overall.att), "(", f4(s$overall.se), ")\n")
  # 4 ô (đợt, năm) có ở cả hai mẫu: (2004,2004), (2004,2005), (2004,2006), (2006,2006)
  o <- data.frame(g = a$group, t = a$t, att = a$att)
  o <- merge(o, data.frame(g = c(2004, 2004, 2004, 2006), t = c(2004, 2005, 2006, 2006)))
  n <- table(d$first.treat[d$year == 2003])
  o$w <- as.numeric(n[as.character(o$g)])
  cat("Callaway-Sant'Anna, chỉ 4 ô chung:", f4(sum(o$att * o$w) / sum(o$w)), "\n")
  if (any(d$first.treat == 0)) {
    g <- aggte(a, type = "group", na.rm = TRUE)
    cat("Callaway-Sant'Anna theo đợt", paste(g$egt, collapse = "/"), ":", paste(f4(g$att.egt), collapse = " / "), "\n")
    # Borusyak, Jaravel và Spiess (2024): ước lượng hiệu ứng cố định trên các quan sát chưa can thiệp,
    # dự báo kết quả phản chứng cho các quan sát đã can thiệp rồi lấy trung bình chênh lệch.
    m <- feols(lemp ~ 1 | countyreal + year, data = d[d$D == 0, ], fixef.rm = "none")
    tr <- d[d$D == 1, ]
    cat("Borusyak và cộng sự (ước lượng điểm):", f4(mean(tr$lemp - predict(m, newdata = tr))),
        " (sai số chuẩn 0,0132 theo did_imputation của Stata, xem nhật ký)\n")
  }
}
bang(mpdta, "Toàn bộ mẫu")
bang(subset(mpdta, first.treat > 0), "Bỏ các hạt chưa bao giờ tăng lương")
