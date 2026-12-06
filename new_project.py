"""
NEW PROJECT INITIALIZER - AI THESIS WORKSPACE (ANTIGRAVITY HYBRID ENGINE v4.0)
Universitas Almuslim - Fakultas Ilmu Komputer - Program Studi Informatika

Skrip 1-Klik untuk menginisiasi proyek skripsi mahasiswa baru:
1. Memvalidasi environment Python, Node.js, dan MCP Server (word-mcp-live & @drawio/mcp).
2. Mengonfigurasi metadata mahasiswa pada config/thesis.yaml & menyinkronkannya ke CONTEXT_SKRIPSI.txt.
3. Menyiapkan struktur workspace (builds, reports, previews, .snapshots) dan taksonomi referensi.
"""

import os
import sys
import shutil
from pathlib import Path
import yaml

WORKSPACE_ROOT = Path(__file__).resolve().parent
SCRIPTS_DIR = WORKSPACE_ROOT / "AI_program" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def print_banner():
    print("=" * 72)
    print("    INISIALISASI PROYEK SKRIPSI BARU - FAKULTAS ILMU KOMPUTER")
    print("         UNIVERSITAS ALMUSLIM (HYBRID LIVE-WORD ENGINE v4.0)     ")
    print("=" * 72)


def check_dependencies():
    print("\n[*] Memeriksa modul Python & integrasi MCP yang diperlukan...")
    required = {
        "docx": "python-docx",
        "yaml": "pyyaml",
        "fitz": "PyMuPDF",
        "PIL": "Pillow",
        "matplotlib": "matplotlib",
        "win32com.client": "pywin32",
    }
    missing = []
    for mod, pkg in required.items():
        try:
            __import__(mod)
            print(f"    [+] Modul '{pkg}' terinstal.")
        except ImportError:
            print(f"    [-] Modul '{pkg}' BELUM terinstal.")
            missing.append(pkg)

    if missing:
        print("\n[!] PERINGATAN: Pasang modul yang kurang dengan perintah:")
        print(f"    pip install {' '.join(missing)}")
    else:
        print("    [+] Seluruh dependensi Python utama siap digunakan!")

    # Cek kesiapan Node.js Diagram Engine & MCP Servers
    render_mjs = WORKSPACE_ROOT / "AI_program" / "diagram_engine" / "render.mjs"
    drawio_mcp = WORKSPACE_ROOT / "AI_program" / "diagram_engine" / "node_modules" / "@drawio" / "mcp" / "src" / "index.js"
    word_mcp = shutil.which("word-mcp-live") or str(Path.home() / ".local" / "bin" / "word-mcp-live.exe")

    print(f"    [{'+' if render_mjs.exists() else '-'}] Auto-SVG Engine   : {'TERSEDIA' if render_mjs.exists() else 'TIDAK DITEMUKAN'}")
    print(f"    [{'+' if drawio_mcp.exists() else '-'}] Draw.io MCP       : {'TERSEDIA' if drawio_mcp.exists() else 'BELUM TERPASANG'}")
    print(f"    [{'+' if os.path.exists(word_mcp) else '-'}] Word Live MCP     : {'TERSEDIA' if os.path.exists(word_mcp) else 'BELUM TERPASANG'}")


def init_workspace():
    print("\n[*] Menyiapkan direktori workspace dan taksonomi referensi...")
    dirs = [
        "workspace/builds",
        "workspace/reports",
        "workspace/previews",
        "REFERENSI/pdf/belum_diverifikasi",
        "REFERENSI/pdf/jurnal",
        "REFERENSI/pdf/buku",
        "REFERENSI/pdf/prosiding",
        "REFERENSI/pdf/laporan_resmi",
        "REFERENSI/pdf/skripsi_tesis",
        "ASSETS/DIAGRAM/GENERATED_TESTS",
        "ASSETS/SCREENSHOOT",
        "AI_program/working",
        "AI_program/working/.snapshots",
        "AI_program/logs",
        "AI_program/temp/svg_cache",
        "OUTPUT",
    ]
    for d in dirs:
        (WORKSPACE_ROOT / d).mkdir(parents=True, exist_ok=True)
    print("    [+] Seluruh folder staging, snapshot, dan taksonomi berhasil disiapkan.")


def setup_thesis_config(interactive=False):
    config_path = WORKSPACE_ROOT / "config" / "thesis.yaml"
    if not config_path.exists():
        print(f"[-] Berkas {config_path} tidak ditemukan.")
        return

    conf = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    thesis = conf.setdefault("thesis", {})

    if interactive:
        print("\n[*] Silakan masukkan metadata skripsi mahasiswa baru (Enter untuk lewati):")
        fields = [
            ("author", "Nama Mahasiswa"),
            ("student_id", "NIM / NPM"),
            ("title", "Judul Skripsi"),
            ("research_object", "Objek/Instansi Riset"),
            ("core_algorithm", "Metode/Algoritma Inti"),
            ("supervisor_1", "Dosen Pembimbing I"),
            ("supervisor_2", "Dosen Pembimbing II"),
        ]
        for key, label in fields:
            curr = thesis.get(key, "")
            val = input(f"    {label:24s} [{curr}]: ").strip()
            if val:
                thesis[key] = val

        config_path.write_text(yaml.dump(conf, allow_unicode=True, sort_keys=False), encoding="utf-8")
        print(f"    [+] Metadata skripsi berhasil diperbarui di {config_path}!")
    else:
        print(f"    [+] Menggunakan konfigurasi yang ada di {config_path}.")

    # Sinkronisasi otomatis dua arah ke CONTEXT_SKRIPSI.txt
    try:
        from sync_context import sync_context_and_yaml
        res = sync_context_and_yaml(WORKSPACE_ROOT)
        print(f"    [+] Sinkronisasi CONTEXT_SKRIPSI.txt <-> thesis.yaml selesai (ready={res['ready']}).")
    except Exception as e:
        print(f"    [!] Peringatan sinkronisasi konteks: {e}")


def main():
    print_banner()
    check_dependencies()
    init_workspace()

    is_interactive = "--interactive" in sys.argv
    setup_thesis_config(interactive=is_interactive)

    print("\n" + "=" * 72)
    print("    PROYEK SKRIPSI BERHASIL DIINISIASI DAN SIAP DIGUNAKAN!   ")
    print("=" * 72)
    print("\nLangkah selanjutnya:")
    print("1. Lengkapi parameter penelitian pada 'CONTEXT_SKRIPSI.txt', lalu jalankan:")
    print("   python AI_program/scripts/sync_context.py --sync")
    print("2. Salin prompt pada 'Chatpertama.txt' ke jendela chat Antigravity Desktop.")
    print("3. Bootstrap dokumen Word aktif pertama kali:")
    print("   python AI_program/scripts/build_skripsi.py --bootstrap")
    print("4. Untuk edit lanjutan tanpa menimpa editan manual/komentar dosen:")
    print("   python AI_program/scripts/docx_sync.py diff")
    print("5. Jalankan audit mutu sebelum finalisasi:")
    print("   python AI_program/scripts/qa_audit.py\n")


if __name__ == "__main__":
    main()
