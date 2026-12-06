"""
RENDER DIAGRAM MODULE - AUTO-SVG ACADEMIC DIAGRAM ENGINE
Universitas Almuslim - Fakultas Ilmu Komputer - Program Studi Informatika
SOP: SOP_DIAGRAM.md v4.0 (Monokrom Standar Almuslim)

Dukungan Engine Otomatis -> Vektor SVG Murni (.svg) & Raster 300 DPI (.png):
1. React Flow Schema + ELK.js / Dagre (.flow.json / .diagram.json) -> .svg (+ opsional HTML React Flow)
2. Graphviz (.dot / .gv) -> .svg (Native `dot` CLI atau @viz-js/viz WASM offline)
3. D2 (.d2) -> .svg (via `d2` CLI dengan layout ELK/Dagre)
4. SVG -> PNG 300 DPI Converter (via Headless Edge Playwright) untuk penyisipan presisi ke Microsoft Word.

Penggunaan CLI:
  python AI_program/scripts/render_diagram.py <input.(flow.json|dot|gv|d2)> [output.svg] [--layout=elk|dagre] [--png]
  python AI_program/scripts/render_diagram.py --all [--png]
"""

import os
import sys
import glob
import shutil
import subprocess
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
ENGINE_DIR = WORKSPACE_ROOT / "AI_program" / "diagram_engine"
RENDER_SCRIPT = ENGINE_DIR / "render.mjs"
SVG_CACHE_DIR = WORKSPACE_ROOT / "AI_program" / "temp" / "svg_cache"

SUPPORTED_EXTENSIONS = (".flow.json", ".diagram.json", ".dot", ".gv", ".d2")


def _find_node_binary():
    node = shutil.which("node")
    if node:
        return node
    win_default = r"C:\Program Files\nodejs\node.exe"
    if os.path.exists(win_default):
        return win_default
    raise RuntimeError("Node.js tidak ditemukan di sistem. Pastikan Node.js terpasang pada PATH.")


def render_to_svg(source_path, output_svg_path=None, layout=None, gv_engine="dot", reactflow_html=None):
    """
    Merender file sumber diagram (.flow.json, .diagram.json, .dot, .gv, .d2) menjadi berkas SVG monokrom otomatis.
    """
    src = Path(source_path).resolve()
    if not src.exists():
        raise FileNotFoundError(f"Berkas sumber diagram tidak ditemukan: {src}")

    if output_svg_path is None:
        name = src.name
        for suf in (".flow.json", ".diagram.json"):
            if name.lower().endswith(suf):
                stem = name[: -len(suf)]
                output_svg_path = src.parent / f"{stem}.svg"
                break
        else:
            output_svg_path = src.with_suffix(".svg")

    out_svg = Path(output_svg_path).resolve()
    out_svg.parent.mkdir(parents=True, exist_ok=True)

    node_bin = _find_node_binary()
    if not RENDER_SCRIPT.exists():
        raise FileNotFoundError(f"Engine renderer tidak ditemukan: {RENDER_SCRIPT}")

    cmd = [node_bin, str(RENDER_SCRIPT), str(src), str(out_svg)]
    if layout:
        cmd.append(f"--layout={layout}")
    if gv_engine and src.suffix.lower() in (".dot", ".gv"):
        cmd.append(f"--gv-engine={gv_engine}")
    if reactflow_html:
        cmd.append(f"--reactflow-html={Path(reactflow_html).resolve()}")

    res = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ENGINE_DIR))
    if res.stdout:
        print(res.stdout.strip())
    if res.returncode != 0:
        err_msg = res.stderr.strip() or res.stdout.strip() or "Unknown renderer error"
        raise RuntimeError(f"Gagal merender diagram '{src.name}' ke SVG: {err_msg}")

    return str(out_svg)


def svg_to_png_300dpi(svg_path, output_png_path=None, dpi=300, scale=3):
    """
    Mengonversi berkas vektor SVG menjadi PNG resolusi tinggi (300 DPI)
    menggunakan PyMuPDF (fitz) secara native 100% offline dan ultra-cepat
    (dengan fallback Playwright Edge jika diperlukan).
    Digunakan otomatis oleh build_skripsi.py saat menyisipkan diagram .svg ke Word (.docx).
    """
    svg_file = Path(svg_path).resolve()
    if not svg_file.exists():
        raise FileNotFoundError(f"File SVG tidak ditemukan: {svg_file}")

    if output_png_path is None:
        SVG_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        output_png_path = SVG_CACHE_DIR / f"{svg_file.stem}.png"

    out_png = Path(output_png_path).resolve()
    out_png.parent.mkdir(parents=True, exist_ok=True)

    # Gunakan cache jika PNG lebih baru daripada SVG
    if out_png.exists() and out_png.stat().st_mtime >= svg_file.stat().st_mtime and out_png.stat().st_size > 0:
        return str(out_png)

    # Metode Utama: PyMuPDF (fitz) native vector SVG renderer (tanpa browser, deterministik, 300 DPI)
    try:
        import fitz
        with fitz.open(str(svg_file)) as doc:
            page = doc[0]
            pix = page.get_pixmap(dpi=dpi, alpha=False)
            pix.save(str(out_png))
        if out_png.exists() and out_png.stat().st_size > 0:
            return str(out_png)
    except Exception:
        pass

    # Fallback: Headless Microsoft Edge lokal via Playwright
    from playwright.sync_api import sync_playwright

    svg_content = svg_file.read_text(encoding="utf-8")
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <style>
    html, body {{
      margin: 0;
      padding: 0;
      background: #ffffff;
      display: inline-block;
    }}
    #wrap {{
      display: inline-block;
      background: #ffffff;
      padding: 8px;
    }}
    svg {{
      display: block;
      background: #ffffff;
    }}
  </style>
</head>
<body>
  <div id="wrap">{svg_content}</div>
</body>
</html>"""

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 2000, "height": 2000}, device_scale_factor=scale)
        page.set_content(html, wait_until="load")
        wrap = page.locator("#wrap")
        wrap.screenshot(path=str(out_png), type="png")
        browser.close()

    return str(out_png)


def render_all_in_directory(diagram_dir="ASSETS/DIAGRAM", also_png=False, layout=None):
    """Merender seluruh berkas sumber diagram (.flow.json, .dot, .gv, .d2) di direktori ke .svg."""
    base = Path(diagram_dir)
    if not base.is_absolute():
        base = WORKSPACE_ROOT / base

    rendered = []
    for root_dir, _, files in os.walk(base):
        for fname in sorted(files):
            low = fname.lower()
            if any(low.endswith(ext) for ext in SUPPORTED_EXTENSIONS):
                src_path = Path(root_dir) / fname
                svg_out = render_to_svg(src_path, layout=layout)
                rendered.append(svg_out)
                if also_png:
                    png_out = Path(svg_out).with_suffix(".png")
                    svg_to_png_300dpi(svg_out, png_out)
                    print(f"[+] PNG 300 DPI tersimpan: {png_out}")
    return rendered


def main():
    args = sys.argv[1:]
    if not args or "--help" in args or "-h" in args:
        print(__doc__)
        return

    also_png = "--png" in args
    layout = None
    gv_engine = "dot"
    rf_html = None
    positional = []

    for a in args:
        if a.startswith("--layout="):
            layout = a.split("=", 1)[1]
        elif a.startswith("--gv-engine="):
            gv_engine = a.split("=", 1)[1]
        elif a.startswith("--reactflow-html="):
            rf_html = a.split("=", 1)[1]
        elif a in ("--png", "--all"):
            continue
        else:
            positional.append(a)

    if "--all" in args:
        target_dir = positional[0] if positional else "ASSETS/DIAGRAM"
        results = render_all_in_directory(target_dir, also_png=also_png, layout=layout)
        print(f"[+] Total {len(results)} diagram SVG berhasil dirender di {target_dir}.")
        return

    if not positional:
        print("[-] Masukkan path file input (.flow.json, .dot, .gv, .d2) atau gunakan --all.")
        sys.exit(1)

    src = positional[0]
    out_svg = positional[1] if len(positional) > 1 else None
    svg_path = render_to_svg(src, out_svg, layout=layout, gv_engine=gv_engine, reactflow_html=rf_html)
    if also_png:
        png_path = Path(svg_path).with_suffix(".png")
        svg_to_png_300dpi(svg_path, png_path)
        print(f"[+] PNG 300 DPI tersimpan: {png_path}")


if __name__ == "__main__":
    main()
