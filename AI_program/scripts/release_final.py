"""
RELEASE FINAL MODULE - HARD QUALITY GATE EKSPOR KE OUTPUT/
Universitas Almuslim - Fakultas Ilmu Komputer - Program Studi Informatika
SOP: AGENTS.md Bagian 16 & 17

Menjamin berkas di OUTPUT/ hanya berasal dari naskah yang LOLOS 100% Quality Gate:
- Menjalankan qa_audit.run_qa_audit() terlebih dahulu.
- Menolak ekspor jika status masih REVIEW (placeholder, sitasi bermasalah, < 80 halaman,
  pelanggaran bullet/IEEE, atau ada komentar/Track Changes aktif di skripsi_aktif.docx).
- Menamakan file final secara baku: SKRIPSI_FINAL_[NAMA_BERSIH]_[TAHUN].docx & .pdf.
"""

import os
import re
import shutil
import sys
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from qa_audit import run_qa_audit
from sync_context import sync_context_and_yaml, is_placeholder


def _sanitize_filename_part(text, fallback="MAHASISWA"):
    if is_placeholder(text):
        return fallback
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", str(text).strip().upper()).strip("_")
    return cleaned if cleaned else fallback


def release_final_thesis(root_dir=None, source_docx=None):
    """
    Memvalidasi Quality Gate dan mengekspor dokumen Word & PDF final ke OUTPUT/.
    Mengembalikan tuple (success: bool, message: str, output_files: list[str]).
    """
    root = Path(root_dir).resolve() if root_dir else WORKSPACE_ROOT

    print("[*] Menjalankan Quality Gate Pre-Flight Audit v3.0 sebelum rilis...")
    passed = run_qa_audit(save_report=True, root_dir=root)
    if not passed:
        msg = (
            "RILIS DITOLAK: Naskah belum lolos Quality Gate v3.0 "
            "(periksa workspace/reports/qa_audit_report.txt untuk rincian perbaikan)."
        )
        print(f"\n[!] {msg}")
        return False, msg, []

    ctx_res = sync_context_and_yaml(root)
    thesis = ctx_res.get("thesis", {})
    author_slug = _sanitize_filename_part(thesis.get("author"), "MAHASISWA")
    year_slug = _sanitize_filename_part(thesis.get("year"), "2026")

    if source_docx:
        src_docx = Path(source_docx) if Path(source_docx).is_absolute() else (root / source_docx)
    else:
        cand_active = root / "workspace" / "skripsi_aktif.docx"
        cand_build = root / "workspace" / "builds" / "skripsi_draft.docx"
        src_docx = cand_active if cand_active.exists() else cand_build

    if not src_docx.exists():
        msg = f"RILIS DITOLAK: Berkas sumber dokumen Word tidak ditemukan ({src_docx})."
        print(f"\n[!] {msg}")
        return False, msg, []

    out_dir = root / "OUTPUT"
    out_dir.mkdir(parents=True, exist_ok=True)

    base_name = f"SKRIPSI_FINAL_{author_slug}_{year_slug}"
    dst_docx = out_dir / f"{base_name}.docx"
    dst_pdf = out_dir / f"{base_name}.pdf"

    shutil.copy2(src_docx, dst_docx)
    exported = [str(dst_docx)]

    src_pdf = src_docx.with_suffix(".pdf")
    if not src_pdf.exists():
        alt_pdf = root / "workspace" / "builds" / "skripsi_draft.pdf"
        if alt_pdf.exists():
            src_pdf = alt_pdf

    if src_pdf.exists():
        shutil.copy2(src_pdf, dst_pdf)
        exported.append(str(dst_pdf))

    msg = f"Rilis final berhasil diekspor ke {out_dir}: {', '.join(Path(p).name for p in exported)}"
    print(f"\n[+] {msg}")
    return True, msg, exported


if __name__ == "__main__":
    ok, _, _ = release_final_thesis()
    sys.exit(0 if ok else 1)
