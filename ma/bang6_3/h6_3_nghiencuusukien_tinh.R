# Tính số liệu cho Hình 6.3 (nghiên cứu sự kiện trên mpdta). Lập 4/12/2026.
# Ước lượng Callaway và Sant'Anna (2021), gói did 2.5.0, đối chứng là hạt chưa tới lượt (như Bảng 6.3),
# kỳ mốc chung (base_period = "universal": hệ số của kỳ −1 bằng 0), sai số chuẩn bootstrap theo cụm hạt.
# Kiểm chéo: aggte(type = "simple") cho −0,0398 (0,0119), khớp dòng 3 Bảng 6.3.
# Chạy: Rscript figures/h6_3_nghiencuusukien_tinh.R  (ghi figures/h6_3_nghiencuusukien.csv)
suppressPackageStartupMessages(library(did))
data(mpdta)
set.seed(20261204)
a <- att_gt("lemp", "year", "countyreal", "first.treat", data = mpdta, control_group = "notyettreated",
            base_period = "universal", est_method = "reg", bstrap = TRUE, biters = 1000, cband = TRUE,
            clustervars = "countyreal")
es <- aggte(a, type = "dynamic", na.rm = TRUE, cband = TRUE)
print(summary(es))
write.csv(data.frame(e = es$egt, att = es$att.egt, se = es$se.egt), "h6_3_nghiencuusukien.csv", row.names = FALSE)
s <- aggte(a, type = "simple"); cat("simple", s$overall.att, s$overall.se, "\n")
