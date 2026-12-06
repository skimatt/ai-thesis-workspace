---
name: skripsi-qa-finalisasi
description: >-
  Use this skill in QA or FINALIZATION mode when running pre-flight quality
  checks (qa_audit.py v3.0), verifying the 10 Quality Control gates, updating
  progress.json, or releasing the final thesis package to OUTPUT/ via
  release_final.py.
---

# Quality Assurance v3.0 & Finalisasi Terkunci

Gunakan prosedur ini pada Mode `QA` dan `FINALIZATION` sebelum menyerahkan naskah akhir ke mahasiswa atau menempatkan berkas di `OUTPUT/`.

## Langkah Kerja Wajib
1. **Sinkronkan Metadata & Referensi**:
   ```powershell
   python AI_program/scripts/sync_context.py --sync
   python AI_program/scripts/sync_references.py check
   ```
2. **Periksa Sinkronisasi Word Aktif (Jika Ada)**:
   ```powershell
   python AI_program/scripts/docx_sync.py diff workspace/skripsi_aktif.docx
   ```
   Pastikan tidak ada komentar dosen yang belum diselesaikan, Track Changes menggantung, atau editan manual yang belum di-`pull` ke `drafts/*.md`.
3. **Jalankan Quality Gate v3.0**:
   ```powershell
   python AI_program/scripts/qa_audit.py
   ```
   Verifikasi hasil pada `workspace/reports/qa_audit_report.txt` dan pastikan seluruh aspek bernilai bersih:
   - 0 placeholder (`[NEEDS USER INPUT]`, `[DATA REQUIRED]`, template `[...]`)
   - 0 pelanggaran IEEE `[1]` dan 0 *orphan citations* (2 arah)
   - 0 aset gambar/diagram hilang
   - 0 simbol bullet (`*`, `-`, `•`)
   - Estimasi ketebalan >= 80 halaman
   - Konfigurasi `config/*.yaml` valid (line spacing `1.5`)
   - `AI_program/logs/progress.json` terbarui otomatis.
4. **Rilis Terkunci ke `OUTPUT/`**:
   ```powershell
   python AI_program/scripts/release_final.py
   ```
   Skrip ini otomatis menolak rilis apabila `qa_audit.py` belum berstatus `PASSED`, dan menamai berkas final sesuai standar: `OUTPUT/SKRIPSI_FINAL_[NAMA]_[TAHUN].docx` dan `.pdf`.
