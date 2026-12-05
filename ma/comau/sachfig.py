# -*- coding: utf-8 -*-
"""Khuôn hình chung của Cuốn 1 (4/12/2026).

Sách in khổ 16 x 24 cm, bề ngang chữ 12,2 cm, ruột MỘT MÀU (như sách PPL). Vì vậy:
- phông TeX Gyre Pagella, cùng phông chính văn;
- vẽ đúng khổ hiển thị: rộng FULL = 12,2 cm (4,8 in), chữ 8,5-9,5 pt, không phóng to/thu nhỏ khi đặt vào sách;
- chỉ dùng thang xám; các nhóm phân biệt bằng độ đậm, kiểu nét, kiểu điểm, không chỉ bằng màu.
Dùng: `from sachfig import *` rồi `fig, ax = figure(h=...)`, vẽ, `save(fig, "ten")`.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

_FDIR = "/usr/share/texmf/fonts/opentype/public/tex-gyre/"
for f in ["texgyrepagella-regular.otf", "texgyrepagella-bold.otf",
          "texgyrepagella-italic.otf", "texgyrepagella-bolditalic.otf"]:
    p = os.path.join(_FDIR, f)
    if os.path.exists(p):
        fm.fontManager.addfont(p)

plt.rcParams.update({
    "font.family": "TeX Gyre Pagella",
    "mathtext.fontset": "custom", "mathtext.rm": "TeX Gyre Pagella",
    "mathtext.it": "TeX Gyre Pagella:italic", "mathtext.bf": "TeX Gyre Pagella:bold",
    "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "legend.fontsize": 8.5,
    "axes.edgecolor": "#333333", "axes.linewidth": 0.7,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": "#333333", "ytick.color": "#333333",
    "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.grid": False, "grid.color": "#DDDDDD", "grid.linewidth": 0.5,
    "legend.frameon": False, "axes.unicode_minus": True,
    "savefig.dpi": 400, "figure.dpi": 100,
})

CM = 1 / 2.54
FULL = 12.2 * CM          # bề ngang chữ
# Thang xám: K = đen nhấn, D = xám đậm, M = xám vừa, L = xám nhạt, XL = nền rất nhạt
K, D, M, L, XL = "#111111", "#4A4A4A", "#8C8C8C", "#C4C4C4", "#EDEDED"
SERIES = [K, M, D, L]                       # thứ tự dùng cho các chuỗi
MARK = ["o", "s", "^", "D", "v"]
LS = ["-", "--", "-.", ":"]
OUT = os.path.dirname(os.path.abspath(__file__))


def figure(h=7.0, w=FULL / CM, **kw):
    """h, w tính bằng cm."""
    return plt.subplots(figsize=(w * CM, h * CM), **kw)


def canvas(h=7.0, w=FULL / CM, xlim=(0, 100), ylim=None):
    """Khung vẽ sơ đồ: hệ tọa độ 0-100 theo chiều ngang, chiều dọc theo tỷ lệ thật."""
    fig, ax = plt.subplots(figsize=(w * CM, h * CM))
    ax.set_axis_off()
    if ylim is None:
        ylim = (0, 100 * h / w)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    fig.subplots_adjust(0, 0, 1, 1)
    return fig, ax


def box(ax, x, y, w, h, text="", tone="white", bold=False, fs=8.5, ec=D, lw=0.8, ls="-", align="center", color=K):
    """Hộp bo góc, (x, y) là góc dưới trái. tone: white | light | mid | dark."""
    fc = {"white": "white", "light": XL, "mid": L, "dark": D}[tone]
    tc = "white" if tone == "dark" else color
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=fc, ec=ec, lw=lw, ls=ls, zorder=2))
    if text:
        tx = x + w / 2 if align == "center" else x + 1.5
        ax.text(tx, y + h / 2, text, ha=align, va="center", fontsize=fs, color=tc,
                fontweight="bold" if bold else "normal", zorder=3, linespacing=1.25)
    return (x, y, w, h)


def arrow(ax, p1, p2, color=D, lw=0.9, ls="-", rad=0.0, head=8):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=head, color=color, lw=lw,
                                 ls=ls, connectionstyle=f"arc3,rad={rad}", shrinkA=1, shrinkB=1, zorder=1))


def save(fig, name, tight=True):
    path = os.path.join(OUT, name + ".png")
    if tight:
        fig.savefig(path, bbox_inches="tight", pad_inches=0.04, facecolor="white")
    else:
        fig.savefig(path, facecolor="white")
    plt.close(fig)
    print("Đã lưu", path)
    return path


def vn(x, nd=1):
    """Số kiểu Việt Nam: dấu phẩy thập phân, dấu trừ U+2212."""
    s = f"{x:.{nd}f}".replace(".", ",")
    return s.replace("-", "−")
