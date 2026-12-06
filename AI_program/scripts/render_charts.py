"""
RENDER CHARTS MODULE - GRAFIK ILMIAH MONOKROM BERARSIR (300 DPI PNG & SVG)
Universitas Almuslim - Fakultas Ilmu Komputer - Program Studi Informatika

Menghasilkan visualisasi data empiris hasil penelitian (BAB IV & BAB V) berbasis matplotlib:
- Tipografi: Times New Roman, hitam murni (#000000), latar putih bersih (#FFFFFF).
- Skema Cetak Monokrom: Menggunakan variasi grayscale + pola arsiran (hatching)
  agar tetap terbaca tajam saat dicetak hitam-putih pada kertas A4 80 gram.
- Prinsip Anti-Halusinasi: Tidak menyediakan data dummy default; seluruh angka wajib
  dipasok oleh data penelitian aktual dari mahasiswa.
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]
plt.rcParams["axes.edgecolor"] = "#000000"
plt.rcParams["axes.linewidth"] = 1.0
plt.rcParams["text.color"] = "#000000"
plt.rcParams["xtick.color"] = "#000000"
plt.rcParams["ytick.color"] = "#000000"


def _save_chart(fig, output_path, also_svg=True):
    out = Path(output_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(str(out), dpi=300, facecolor="#FFFFFF", bbox_inches="tight")
    if also_svg and out.suffix.lower() != ".svg":
        fig.savefig(str(out.with_suffix(".svg")), facecolor="#FFFFFF", bbox_inches="tight")
    plt.close(fig)
    return str(out)


def render_ranking_bar_chart(
    output_path,
    labels,
    scores,
    xlabel="Alternatif",
    ylabel="Nilai Preferensi",
    title="",
    horizontal=False,
    also_svg=True,
):
    """
    Membuat grafik batang monokrom untuk visualisasi peringkat SPK (WP, SAW, TOPSIS, AHP)
    atau perbandingan skor pengujian aktual.
    """
    if not labels or not scores or len(labels) != len(scores):
        raise ValueError("Data 'labels' dan 'scores' wajib tidak kosong dan panjangnya sama.")

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    idx = np.arange(len(labels))

    if horizontal:
        bars = ax.barh(idx, scores, color="#D9D9D9", edgecolor="#000000", hatch="///", linewidth=1.0, height=0.58)
        ax.set_yticks(idx)
        ax.set_yticklabels(labels, fontsize=10)
        ax.invert_yaxis()
        ax.set_xlabel(ylabel, fontsize=11, fontweight="bold")
        ax.set_ylabel(xlabel, fontsize=11, fontweight="bold")
        ax.grid(axis="x", linestyle="--", linewidth=0.5, color="#888888", alpha=0.6)
        ax.set_axisbelow(True)
        for bar, val in zip(bars, scores):
            ax.text(
                bar.get_width() + (max(scores) * 0.015 if max(scores) > 0 else 0.01),
                bar.get_y() + bar.get_height() / 2,
                f"{val:.4f}" if isinstance(val, float) and val < 10 else f"{val:g}",
                va="center",
                ha="left",
                fontsize=9,
            )
        ax.set_xlim(0, max(scores) * 1.18 if max(scores) > 0 else 1)
    else:
        bars = ax.bar(idx, scores, color="#D9D9D9", edgecolor="#000000", hatch="///", linewidth=1.0, width=0.55)
        ax.set_xticks(idx)
        ax.set_xticklabels(labels, fontsize=10, rotation=15 if len(labels) > 5 else 0)
        ax.set_xlabel(xlabel, fontsize=11, fontweight="bold")
        ax.set_ylabel(ylabel, fontsize=11, fontweight="bold")
        ax.grid(axis="y", linestyle="--", linewidth=0.5, color="#888888", alpha=0.6)
        ax.set_axisbelow(True)
        for bar, val in zip(bars, scores):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + (max(scores) * 0.018 if max(scores) > 0 else 0.01),
                f"{val:.4f}" if isinstance(val, float) and val < 10 else f"{val:g}",
                ha="center",
                va="bottom",
                fontsize=9,
            )
        ax.set_ylim(0, max(scores) * 1.16 if max(scores) > 0 else 1)

    if title:
        ax.set_title(title, fontsize=11.5, fontweight="bold", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return _save_chart(fig, output_path, also_svg=also_svg)


def render_confusion_matrix_plot(
    output_path,
    matrix,
    class_names,
    title="Confusion Matrix Hasil Pengujian",
    also_svg=True,
):
    """
    Membuat plot Confusion Matrix grayscale beranotasi angka untuk skripsi AI / Machine Learning.
    """
    arr = np.array(matrix, dtype=float)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1] or arr.shape[0] != len(class_names):
        raise ValueError("Dimensi matriks harus NxN sesuai panjang class_names.")

    fig, ax = plt.subplots(figsize=(5.6, 4.8))
    im = ax.imshow(arr, interpolation="nearest", cmap="Greys")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    tick_marks = np.arange(len(class_names))
    ax.set_xticks(tick_marks)
    ax.set_yticks(tick_marks)
    ax.set_xticklabels(class_names, fontsize=10)
    ax.set_yticklabels(class_names, fontsize=10)
    ax.set_xlabel("Kelas Prediksi", fontsize=11, fontweight="bold")
    ax.set_ylabel("Kelas Aktual", fontsize=11, fontweight="bold")
    if title:
        ax.set_title(title, fontsize=11.5, fontweight="bold", pad=10)

    thresh = arr.max() / 2.0 if arr.max() > 0 else 0.5
    for i in range(arr.shape[0]):
        for j in range(arr.shape[1]):
            val = int(arr[i, j]) if arr[i, j].is_integer() else round(arr[i, j], 2)
            ax.text(
                j,
                i,
                str(val),
                ha="center",
                va="center",
                fontsize=11,
                fontweight="bold",
                color="#FFFFFF" if arr[i, j] > thresh else "#000000",
            )

    return _save_chart(fig, output_path, also_svg=also_svg)


def render_metrics_comparison_chart(
    output_path,
    categories,
    series_dict,
    xlabel="Metrik Evaluasi",
    ylabel="Skor (%)",
    title="",
    also_svg=True,
):
    """
    Grafik batang multi-seri monokrom dengan kombinasi warna grayscale + arsiran berbeda
    untuk perbandingan metrik model atau hasil rekapitulasi kuesioner UAT/SUS.
    """
    if not categories or not series_dict:
        raise ValueError("Data 'categories' dan 'series_dict' wajib diisi.")

    n_cats = len(categories)
    n_series = len(series_dict)
    x = np.arange(n_cats)
    total_width = 0.76
    bar_w = total_width / max(n_series, 1)

    hatches = ["///", "...", "xxx", "\\\\\\", "+++", "---"]
    shades = ["#F2F2F2", "#BFBFBF", "#8C8C8C", "#595959", "#D9D9D9", "#A6A6A6"]

    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    max_val = 0
    for s_idx, (sname, vals) in enumerate(series_dict.items()):
        if len(vals) != n_cats:
            raise ValueError(f"Panjang seri '{sname}' harus sama dengan jumlah categories.")
        offset = (s_idx - (n_series - 1) / 2.0) * bar_w
        bars = ax.bar(
            x + offset,
            vals,
            width=bar_w,
            label=sname,
            color=shades[s_idx % len(shades)],
            edgecolor="#000000",
            hatch=hatches[s_idx % len(hatches)],
            linewidth=0.9,
        )
        max_val = max(max_val, max(vals) if vals else 0)
        for bar, v in zip(bars, vals):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + (max_val * 0.015 if max_val > 0 else 0.5),
                f"{v:g}",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )

    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=10)
    ax.set_xlabel(xlabel, fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=11, fontweight="bold")
    ax.set_ylim(0, max_val * 1.18 if max_val > 0 else 100)
    ax.grid(axis="y", linestyle="--", linewidth=0.5, color="#888888", alpha=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=True, edgecolor="#000000", facecolor="#FFFFFF", fontsize=9.5)
    if title:
        ax.set_title(title, fontsize=11.5, fontweight="bold", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return _save_chart(fig, output_path, also_svg=also_svg)
