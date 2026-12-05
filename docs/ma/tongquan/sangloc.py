#!/usr/bin/env python3
"""Sàng lọc bản ghi Semantic Scholar (banghi_s2.csv) ở mức tiêu đề (đọc thêm tóm tắt khi tiêu đề chưa rõ).
Quyết định do người đọc mã hóa bằng tay theo chỉ số dòng sau khi gộp trùng; script chỉ ghi lại và đếm.
Mã loại: E1 không phải bối cảnh Việt Nam; E2 thử nghiệm lâm sàng, y tế công cộng hành vi; E3 không đánh giá một can thiệp công
(yếu tố quyết định, hành vi tư nhân, thử nghiệm đo sở thích, cú sốc tự nhiên, lịch sử, bài phương pháp); E4 bản trùng, luận án, mục đăng ký, không phải bài nghiên cứu;
E5 bản ghi chỉ khớp từ khóa biến công cụ và tiêu đề không có từ khóa chính sách (loại tự động).
Mã lĩnh vực: GD giáo dục; YT y tế; GN giảm nghèo, an sinh, tín dụng, nông nghiệp và nông thôn; DN doanh nghiệp; TM thương mại và đầu tư;
MT môi trường; LD lao động và bảo hiểm xã hội; QT quản trị công và thể chế; HT hạ tầng; DD đất đai; K khác.
"""
import csv, re, collections
R = list(csv.DictReader(open("banghi_s2.csv", encoding="utf-8")))
def norm(t): return re.sub(r"[^a-z0-9]", "", t.lower())[:60]
seen, out = {}, []
for r in sorted(R, key=lambda r: -int(r["trich_dan"] or 0)):
    k = norm(r["tieu_de"])
    if k in seen:
        seen[k]["phuong_phap"] = "+".join(sorted(set(seen[k]["phuong_phap"].split("+")) | set(r["phuong_phap"].split("+")))); continue
    seen[k] = r; out.append(r)
out.sort(key=lambda r: (r["phuong_phap"], r["nam"]))
INC = """0 DD;1 HT;2 DN;4 HT;6 GN;7 YT;11 YT;12 TM;19 GN;22 HT;26 YT;27 HT;28 QT;29 YT;30 GN;32 TM;34 GN;35 GN;40 HT;41 YT;42 TM;43 YT;46 DD;49 GN;50 LD;52 GN;53 YT;55 DN;58 GN;60 YT;64 GN;66 LD;68 HT;71 DD;72 DN;76 GN;77 YT;83 K;84 TM;86 QT;90 TM;91 MT;92 YT;93 K;95 LD;96 K;97 K;99 TM;100 YT;101 LD;103 GN;105 LD;106 LD;107 MT;109 MT;111 MT;112 GD;113 QT;118 LD;121 MT;122 QT;123 DN;128 K;131 HT;133 YT;134 YT;137 YT;139 YT;141 LD;142 MT;143 GN;145 DN;146 DN;147 LD;148 DN;149 DN;150 GN;154 HT;155 GD;156 LD;157 GN;161 LD;164 MT;165 GN;168 K;177 DD;190 TM;200 DD;203 GN;234 GN;259 GN;261 GN;271 DN;278 GN;281 GN;321 K;362 GN;390 GN;410 TM;416 YT;428 GN;432 GN;433 GN;437 GN;438 GN;439 GN;442 GN;447 MT;450 GN;452 GN;456 GN;461 GN;472 YT;475 MT;482 YT;486 GN;491 DN;495 MT;496 GN;507 MT;508 GN;511 GD;521 GN;528 GD;548 GN;554 GN;555 QT;581 GD;582 QT;584 YT;610 GN;615 DN;621 K;629 YT;632 DN;643 DN;650 DN;654 TM;663 QT;665 DN;671 DN;672 K;674 DN;675 DN;691 MT;692 MT;705 K;715 GD;717 QT;731 QT;745 MT;749 GD;756 YT;774 DN;775 QT;776 YT;779 YT;785 YT;787 GD;788 GD;793 LD;794 GN;795 LD;796 K;801 LD;802 K;803 TM;804 TM"""
inc = {int(a.split()[0]): a.split()[1] for a in INC.split(";")}
E1 = "3 9 14 17 24 31 36 44 78 81 88 108 115 124 125 127 230 383 407 408 413 414 434 468 478 556 557 559 564 566 575 579 586 587 597 611 612 616 617 619 622 623 651 667 668 686 733 738 740 742 743 751 755 763 767 777 778 782 790 792 797"
E2 = "74 75 110 169 170 171 424 425 427 431 469 485 500 503 509 558 560 567 572 583 598 599 601 602 618 620 630 634 637 645 646 647 648 649 657 658 660 661 662 664 670 676 679 680 681 682 683 684 685 690 693 694 695 697 699 700 701 702 703 704 706 707 708 713 718 720 721 722 723 724 726 727 728 729 734 736 737 739 741 744 746 747 750 752 754 757 760 761 764 765 766 773"
# Ghi chú E4: bản ghi 15 là bản đăng tạp chí năm 2011 của Mu và van de Walle, cùng nghiên cứu với bản làm việc năm 2007
# ở bản ghi 4 (được giữ). Đếm theo nghiên cứu nên bản 15 mang mã trùng; danh sách 41 nghiên cứu dẫn bản đăng tạp chí.
E4 = "10 15 16 21 25 37 82 104 135 136 138 172 409 412 459 460 565 574 576 580 592 595 605 608 613 624 639 641 642 655 656 669 673 687 689 709 711 712 730 780 783 784 786 789 800"
e1, e2, e4 = (set(map(int, s.split())) for s in (E1, E2, E4))
kw = re.compile(r"polic|program|reform|insurance|law|agreement|subsid|credit|pension|transfer|tax|minimum wage|land|titl|decentral|trade|fta|wto|scheme|project|interven|regulat|liberal", re.I)
with open("sangloc_ketqua.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["chi_so", "quyet_dinh", "linh_vuc", "phuong_phap", "nam", "trich_dan", "doi", "tieu_de", "nguon", "tac_gia"])
    for i, r in enumerate(out):
        if i in inc: q, lv = "GIU", inc[i]
        elif i in e1: q, lv = "E1", ""
        elif i in e2: q, lv = "E2", ""
        elif i in e4: q, lv = "E4", ""
        elif r["phuong_phap"] == "IV" and not kw.search(r["tieu_de"]): q, lv = "E5", ""
        else: q, lv = "E3", ""
        r["q"], r["lv"] = q, lv
        w.writerow([i, q, lv, r["phuong_phap"], r["nam"], r["trich_dan"], r["doi"], r["tieu_de"], r["nguon"], r["tac_gia"]])
print("Ban ghi tai ve:", len(R), "| sau gop trung tieu de:", len(out))
print("Quyet dinh:", dict(collections.Counter(r["q"] for r in out)))
G = [r for r in out if r["q"] == "GIU"]
print("Giu theo linh vuc:", collections.Counter(r["lv"] for r in G).most_common())
pp = collections.Counter()
for r in G:
    for p in r["phuong_phap"].split("+"): pp[p] += 1
print("Giu theo phuong phap (mot bai co the nhieu nhan):", pp.most_common())
print("Giu theo giai doan:", collections.Counter("2000-09" if int(r["nam"]) < 2010 else "2010-14" if int(r["nam"]) < 2015 else "2015-19" if int(r["nam"]) < 2020 else "2020-25" for r in G))
x = collections.Counter((r["lv"], p) for r in G for p in r["phuong_phap"].split("+"))
lvs = ["GD", "YT", "GN", "DN", "TM", "MT", "LD", "QT", "HT", "DD", "K"]; pps = ["RCT", "DiD", "RDD", "PSM", "SCM", "IV"]
print("lv  " + " ".join(f"{p:>4}" for p in pps) + "  so bai")
for l in lvs: print(f"{l:3} " + " ".join(f"{x[(l,p)]:4d}" for p in pps) + f"  {sum(1 for r in G if r['lv']==l):4d}")
print("Co tom tat trong nhom giu:", sum(1 for r in G if r["tom_tat"]), "/", len(G))
