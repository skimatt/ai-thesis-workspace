---
name: skripsi-penulisan-bab
description: >-
  Use this skill in WRITING mode when drafting or revising thesis chapters
  (drafts/00_BAGIAN_AWAL.md through drafts/08_DAFTAR_RIWAYAT_HIDUP.md)
  following Universitas Almuslim 6-chapter format, deductive/inductive academic
  Indonesian, strict anti-bullet alphanumeric numbering, Harvard citations, and
  OMML LaTeX equations.
---

# Penulisan Naskah Akademik BAB I–VI (Human-Authored)

Gunakan prosedur ini pada Mode `WRITING` dengan mematuhi `AGENTS.md`, `CONTEXT_SKRIPSI.txt`, dan `SOP/AI_AGENTS_SOP_PEDOMAN_SKRIPSI_ALMUSLIM.md`.

## Langkah Kerja
1. **Sinkronkan Konteks Tunggal Terlebih Dahulu**:
   ```powershell
   python AI_program/scripts/sync_context.py --sync
   ```
   Pastikan seluruh parameter (judul, objek riset, metode, kriteria, rumusan masalah) telah terkunci di `CONTEXT_SKRIPSI.txt` & `config/thesis.yaml`. Tandai bagian tanpa data riil dengan `[DATA REQUIRED]` atau `[NEEDS USER INPUT]`.
2. **Kaidah Bahasa & Format Naskah**:
   - Gunakan Bahasa Indonesia baku EYD V dengan struktur paragraf deduktif/induktif yang jelas; hindari kalimat klise/promosi (*AI slop*).
   - Cetak miring (*italic*) istilah asing (misal: *Weighted Product*, *Black Box Testing*, *database*).
   - **Strict Anti-Bullet Rule**: Dilarang menggunakan simbol `*`, `-`, atau `•` pada rincian daftar. Wajib gunakan penomoran alfanumerik bertingkat (`1.`, `a.`, `1)`, `(1)`).
   - **Sitasi Harvard Konsisten**: Gunakan `(Nama, Tahun)` atau `Nama (Tahun)` yang merujuk pada entri berstatus `VERIFIED`/`USED` di `REFERENSI/reference_registry.yaml`. Dilarang keras memakai gaya IEEE `[1]`.
   - **Rumus Matematika**: Tulis dalam blok `$$...$$` pada baris tersendiri agar terkonversi menjadi objek persamaan native Word (OMML).
3. **Target Kedalaman Naskah**:
   - Kembangkan analisis sistem, formulasi algoritma, pemodelan basis data, implementasi kode/antarmuka nyata, serta pembahasan pengujian secara mendalam hingga memenuhi batas minimal **80 halaman** (~24.000+ kata beserta tabel dan diagram).
4. **Sinkronisasi ke Word**:
   - Jika `workspace/skripsi_aktif.docx` belum ada, gunakan `build_skripsi.py --bootstrap`.
   - Jika `workspace/skripsi_aktif.docx` sudah aktif dan diedit mahasiswa, terapkan perubahan secara bedah titik menggunakan skill `skripsi-word-live`.
