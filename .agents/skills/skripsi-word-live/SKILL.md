---
name: skripsi-word-live
description: >-
  Use this skill when reading, inspecting, editing, formatting, or synchronizing
  the active Microsoft Word thesis document (workspace/skripsi_aktif.docx) via
  Word Live MCP (word-mcp-live) and docx_sync.py without overwriting manual user
  edits or supervisor comments.
---

# Pengelolaan Word Live & Sinkronisasi Non-Destruktif

Gunakan prosedur ini setiap kali pengguna meminta revisi dokumen Word, pengecekan komentar dosen pembimbing, pemeriksaan Track Changes, atau pembaruan bagian tertentu pada naskah skripsi `.docx`.

## Prinsip Mutlak
1. **Dilarang Menimpa Dokumen Aktif**: Jika `workspace/skripsi_aktif.docx` sudah ada, jangan jalankan `build_skripsi.py --force-rebuild` tanpa persetujuan eksplisit pengguna.
2. **Inspeksi Sebelum Edit**: Selalu periksa perubahan manual mahasiswa, komentar Word, dan Track Changes terlebih dahulu sebelum menyentuh isi `.docx`.

## Langkah Kerja Wajib
1. **Cek Status & Diff Word Aktif**:
   ```powershell
   python AI_program/scripts/docx_sync.py diff workspace/skripsi_aktif.docx
   ```
   Tinjau output dan berkas `workspace/reports/word_diff_report.md`:
   - Laporkan kepada mahasiswa jika ditemukan komentar baru dari dosen pembimbing atau editan manual di paragraf tertentu.
2. **Tarik Perubahan Manual ke Backup Markdown (Jika Ada Perubahan)**:
   ```powershell
   python AI_program/scripts/docx_sync.py pull workspace/skripsi_aktif.docx
   ```
3. **Lakukan Edit Bedah Titik via Word Live MCP (`word`)**:
   - Gunakan tool `word_live_*` (dari server MCP `word` / `word-mcp-live`) untuk menyunting paragraf, heading, persamaan, atau komentar secara langsung pada dokumen yang terbuka di Microsoft Word.
   - Saat menerapkan revisi bimbingan dosen, nyalakan **Track Changes** (`word_live_toggle_track_changes`) agar pengguna dapat melakukan *Accept/Reject* atau `Ctrl+Z` per aksi.
   - Jika menyisipkan atau mengubah tabel melalui Word MCP, jalankan penataan tabel tiga garis terbuka:
     ```powershell
     python -c "import sys; sys.path.insert(0, 'AI_program/scripts'); from table_styler import restyle_all_tables_in_docx; print(restyle_all_tables_in_docx('workspace/skripsi_aktif.docx'))"
     ```
4. **Simpan Snapshot Baseline Terbaru**:
   ```powershell
   python AI_program/scripts/docx_sync.py snapshot workspace/skripsi_aktif.docx
   ```
   Lalu jalankan `pull` jika perubahan perlu dicerminkan kembali ke `drafts/*.md`.

## Bootstrap Awal (Hanya Sekali di Awal Proyek)
Jika `workspace/skripsi_aktif.docx` belum ada sama sekali:
```powershell
python AI_program/scripts/build_skripsi.py --bootstrap
```
