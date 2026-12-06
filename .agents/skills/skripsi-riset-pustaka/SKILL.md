---
name: skripsi-riset-pustaka
description: >-
  Use this skill in RESEARCH mode when searching academic journals or books,
  verifying citations, integrating with Mendeley MCP or scientific-literature
  skills, and updating REFERENSI/reference_registry.yaml, index.md,
  bibliography.bib, and drafts/07_DAFTAR_PUSTAKA.md.
---

# Riset Pustaka Terverifikasi & Katalog Single Source of Truth

Gunakan prosedur ini pada Mode `RESEARCH` agar seluruh klaim ilmiah mematuhi prinsip **NO SOURCE, NO CLAIM** dan sistem sitasi **Harvard (Nama, Tahun)**.

## Prinsip Mutlak
1. Hanya literatur berstatus `VERIFIED` atau `USED` di `REFERENSI/reference_registry.yaml` yang boleh dikutip di BAB I–VI.
2. Dilarang mengarang nama penulis, tahun, judul, volume, halaman, atau DOI/URL.
3. Simpan PDF referensi ke subfolder taksonomi yang tepat di `REFERENSI/pdf/` (`jurnal/`, `buku/`, `prosiding/`, `laporan_resmi/`, `skripsi_tesis/`).

## Langkah Kerja
1. **Pencarian & Akuisisi Literatur**:
   - Gunakan server MCP `mendeley` (`search_references`, `list_references`, `import_and_analyze_pdf`, `repair_metadata_via_doi`) untuk koleksi pustaka lokal pengguna.
   - Atau gunakan skill `literature-search-openalex`, `literature-search-europepmc`, `pubmed-database`, maupun `citation-checker` untuk memverifikasi metadata resmi dan DOI.
2. **Pencatatan ke Single Source of Truth**:
   Tambahkan sumber ke `REFERENSI/reference_registry.yaml` menggunakan CLI:
   ```powershell
   python AI_program/scripts/sync_references.py add --title "Judul" --authors "Penulis 1;Penulis 2" --year 2024 --type jurnal --journal "Nama Jurnal" --volume "5" --issue "2" --pages "10-20" --doi "10.xxxx/..." --pdf "REFERENSI/pdf/jurnal/REF-001_nama_2024.pdf" --status VERIFIED
   ```
3. **Sinkronisasi Otomatis Katalog & Daftar Pustaka**:
   ```powershell
   python AI_program/scripts/sync_references.py sync
   python AI_program/scripts/sync_references.py check
   ```
   Perintah ini otomatis menghasilkan `REFERENSI/index.md`, `REFERENSI/bibliography.bib`, dan `drafts/07_DAFTAR_PUSTAKA.md` dalam format Harvard alfabetis.
