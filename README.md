# AI Thesis Workspace Template
### Lingkungan Kerja Penulisan Skripsi Akademik Informatika Terkontrol & Anti-Halusinasi

[![Academic Integrity](https://img.shields.io/badge/Academic%20Integrity-Permendikbudristek%2039%2F2021-0052cc.svg)](https://peraturan.go.id/id/permendikbudristek-no-39-tahun-2021)
[![University Guidelines](https://img.shields.io/badge/Standard-Universitas%20Almuslim-008080.svg)](#)
[![Python Version](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](#)
[![Document Standard](https://img.shields.io/badge/Document-A4%20%7C%204--4--3--3%20cm-success.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)](#)

---

## 📌 Ringkasan

**AI Thesis Workspace Template** adalah repositori tata kelola dan lingkungan kerja komprehensif yang dirancang untuk mendampingi mahasiswa Program Studi Informatika dalam menyusun naskah skripsi akademik yang sah (*human-authored*).

Workspace ini menerapkan sistem kontrol bertingkat untuk memastikan interaksi dengan AI Coding Assistant tetap disiplin, presisi, berakar pada fakta empiris, dan sepenuhnya aman dari fabrikasi data maupun sitasi fiktif.

---

## 🛡️ 4 Pilar Anti-Halusinasi (Core Governance)

Seluruh proses komputasi dan penulisan terikat pada 4 prinsip mutlak:

1. **DO NOT INVENT** — Dilarang menciptakan fakta, teori, regulasi, atau klaim yang tidak berakar pada dokumen resmi.
2. **NO SOURCE, NO CLAIM** — Tidak ada klaim ilmiah atau sitasi tanpa sumber nyata berstatus `VERIFIED` di katalog pustaka.
3. **NO DATA, NO RESULT** — Dilarang mengarang responden, angka akurasi, matriks kebingungan (*confusion matrix*), atau hasil pengujian sebelum data riil diserahkan.
4. **NO APPROVAL, NO STRUCTURAL CHANGE** — Judul, rumusan masalah, batasan, dan metodologi yang telah dikunci pembimbing tidak boleh dirombak tanpa instruksi eksplisit.

---

## 🗂️ Struktur Direktori

```text
ai-thesis-workspace/
├── new_project.py                              # Generator otomatis 1-klik untuk project mahasiswa/klien baru
├── AGENTS.md                                   # Pusat kendali master governance, aturan 6-level, & Python Policy
├── CONTEXT_SKRIPSI.txt                         # Berkas master data penelitian, metode, & status riset (Clean Template)
├── konteks.txt                                 # Pointer resmi ke CONTEXT_SKRIPSI.txt
├── CHEATSHEET_PROMPT.md                        # Repositori 30+ prompt siap pakai untuk 7 mode kerja & per-BAB
├── Chatpertama.txt                             # Prompt inisiasi sinkronisasi saat membuka sesi chat baru
├── MCP_TOOLKIT_GUIDE.md                        # Panduan integrasi Athenaeum MCP, draw.io MCP, Word MCP, & Toolkit
│
├── config/                                     # Konfigurasi Deklaratif Proyek Skripsi (YAML Driven)
│   ├── thesis.yaml                             # Metadata mahasiswa, judul, pembimbing, metodologi & pilar riset
│   ├── document.yaml                           # Standar kertas (A4), margin (4-4-3-3), tipografi (TNR 12/14), spasi 1.5
│   └── chapters.yaml                           # Toggle modular bab aktif (Mode 5-BAB vs 6-BAB otomatis)
│
├── workspace/                                  # Area Staging Mahasiswa & Artefak Ekspor
│   ├── builds/                                 # Hasil kompilasi final skripsi_draft.docx & skripsi_draft.pdf
│   ├── previews/                               # Pratinjau bab terisolasi & potongan naskah
│   └── reports/                                # Laporan inspeksi otomatis (qa_audit_report.txt & .json)
│
├── drafts/                                     # Draf kerja naskah bertahap berbasis Markdown (Anti-Limit Token)
│   ├── 00_BAGIAN_AWAL.md                       # Cover, Pengesahan, Pernyataan, Kata Pengantar, Abstrak ID & EN
│   ├── 01_BAB_I.md                             # Pendahuluan, Latar Belakang, Rumusan, Batasan, Tujuan, Manfaat
│   ├── 02_BAB_II.md                            # Tinjauan Pustaka, Matriks Penelitian Terdahulu, Landasan Teori
│   ├── 03_BAB_III.md                           # Metodologi, Analisis Kebutuhan, Perancangan UML/ERD, Algoritma
│   ├── 04_BAB_IV.md                            # Implementasi Antarmuka, Hasil Hitung Faktual, Pengujian Black Box/UAT
│   ├── 05_BAB_V.md                             # Kesimpulan sinkron tujuan & Saran pengembangan
│   ├── 06_BAB_VI.md                            # Bab Penutup Opsional (Jika mengaktifkan mode 6-BAB)
│   ├── 07_DAFTAR_PUSTAKA.md                    # Daftar Pustaka Harvard alfabetis terverifikasi
│   └── 08_DAFTAR_RIWAYAT_HIDUP.md              # Riwayat Hidup Penulis baku akademik
│
├── AI_program/                                 # Direktori kerja internal agent
│   ├── README.md                               # Regulasi isolasi berkas kerja sementara
│   ├── diagram_engine/                         # Node.js Auto-SVG Engine (React Flow + ELK.js/Dagre + Graphviz WASM + D2)
│   │   ├── package.json                        # Dependensi elkjs, @dagrejs/dagre, @viz-js/viz, @xyflow/react
│   │   └── render.mjs                          # Renderer otomatis .flow.json / .dot / .d2 -> Vektor SVG monokrom
│   ├── scripts/                                # Core Engine Skrip Otomasi Dokumen & Visual
│   │   ├── create_template_docx.py             # Generator template Word baku resmi Almuslim (Spasi 1.5)
│   │   ├── build_skripsi.py                    # Master Compiler: 2-Pass Precision, Native TOC, Formula OMML, Auto-SVG
│   │   ├── render_academic_diagrams.py         # Generator Use Case, Chen ERD, DFD 0/1, Swimlane, Flowchart, Arsitektur
│   │   ├── render_charts.py                    # Grafik evaluasi & perangkingan monokrom berarsir (300 DPI)
│   │   ├── sync_context.py                     # Sinkronisasi 2-arah CONTEXT_SKRIPSI.txt <-> config/thesis.yaml
│   │   ├── sync_references.py                  # Single Source of Truth pustaka -> index.md, .bib, 07_DAFTAR_PUSTAKA.md
│   │   ├── docx_sync.py                        # Deteksi diff manual Word, Comments, Track Changes, & pull -> MD
│   │   ├── table_styler.py                     # Academic Open Table Builder (tiga garis monokrom) + restyle in-place
│   │   ├── render_diagram.py                   # CLI Unified Auto-SVG Renderer & SVG->PNG 300 DPI Converter
│   │   ├── qa_audit.py                         # Pre-Flight Quality Gate Inspector v3.0 (10 aspek QC + progress.json)
│   │   └── release_final.py                    # Hard Gate rilis final ke OUTPUT/ hanya jika QA PASSED
│   ├── working/                                # Draf kerja naskah yang sedang diedit
│   │   ├── template_skripsi_almuslim.docx      # Master template Word baku (A4, 4-4-3-3 cm, Section Breaks)
│   │   ├── skripsi_compiled_preview.docx       # Berkas Word hasil kompilasi build_skripsi.py
│   │   └── skripsi_compiled_preview.pdf        # Berkas PDF hasil rendering Microsoft Word COM
│   ├── logs/                                   # Riwayat pemeriksaan & state tracking
│   │   └── progress.json                       # State machine pelacakan status penulisan per-subbab
│   └── temp/                                   # Berkas cache & intermediate conversion
│
├── ASSETS/                                     # Material visual penunjang naskah
│   ├── logo_umuslim.jpg                        # Logo resmi institusi untuk halaman judul
│   ├── DIAGRAM/                                # Berkas sumber diagram (.flow.json, .dot, .d2) & hasil vektor (.svg)
│   │   ├── SOP.md                              # Pedoman teknis diagram Auto-SVG monokromatik v4.0
│   │   ├── STANDARD_EXAMPLES/                  # Gambar acuan resmi UML Use Case, Simbol Chen ERD, DFD Level 0
│   │   └── GENERATED_TESTS/                    # Hasil render otomatis SVG (ELK.js, Dagre, Graphviz) siap pakai
│   └── SCREENSHOOT/                            # Bukti tangkapan layar sistem riil dari mahasiswa
│
├── CONTOH_SKRIPSI/                             # Berkas pembanding format dan anatomi akademik
│   └── Contoh_skripsi.docx                     # Contoh skripsi metode WP (Arza Ulfa S.)
│
├── OUTPUT/                                     # Direktori khusus dokumen final yang lolos Quality Gate
│   └── README.md                               # Kriteria kelolosan dokumen siap cetak
│
├── REFERENSI/                                  # Repositori literatur ilmiah primer & sekunder
│   ├── index.md                                # Master catalog pustaka terverifikasi (REF-001 dst.)
│   ├── bibliography.bib                        # Format standar BibTeX untuk integrasi Mendeley/Zotero
│   ├── reference_registry.yaml                 # Skema metadata pustaka terstruktur & DOI terverifikasi
│   └── pdf/                                    # Taksonomi penyimpanan berkas PDF fisik referensi
│       ├── belum_diverifikasi/                 # PDF baru yang menunggu audit verifikasi
│       ├── jurnal/                             # Artikel jurnal ilmiah terindeks SINTA/Scopus
│       ├── buku/                               # E-book & textbook rujukan
│       ├── prosiding/                          # Makalah seminar nasional/internasional
│       ├── laporan_resmi/                      # Whitepaper, regulasi pemerintah, dokumentasi standar
│       └── skripsi_tesis/                      # Skripsi/tesis pembanding terdahulu
│
└── SOP/                                        # Standar Operasional Prosedur teknis
    ├── INDEX_SOP.md                            # Pemetaan direktori seluruh dokumen SOP
    ├── AI_AGENTS_SOP_PEDOMAN_SKRIPSI_ALMUSLIM.md # SOP Format, Layout, Margin, & Struktur BAB I–V
    ├── AI_AGENTS_WRITING_INTEGRITY_HUMAN_AUTHORED_SOP.md # SOP Integritas AI (Permendikbud 39/2021)
    ├── SOP_DIAGRAM.md                          # SOP Diagram Auto-SVG (React Flow + Dagre/ELK.js, Graphviz, D2) v4.0
    └── SOP_REFERENSI.md                        # SOP Tata kelola siklus hidup referensi Harvard & Mendeley
```

---

## ⚡ Alur Cepat Memulai (Quick Start)

### 1. Inisiasi Sesi Chat Pertama
Saat memulai percakapan baru dengan AI Assistant (Antigravity, Cursor, Claude, atau ChatGPT), salin dan kirim isi berkas:
👉 **[Chatpertama.txt](Chatpertama.txt)**  
*Agent akan menjalankan audit pasif dan mengonfirmasi kesiapan lingkungan kerja tanpa mengubah file.*

### 2. Definisikan Data Penelitian Anda
Buka dan lengkapi atribut penelitian pada:
👉 **[CONTEXT_SKRIPSI.txt](CONTEXT_SKRIPSI.txt)**  
Isi nama, judul, rumusan masalah, metode, dan objek penelitian. Bagian yang belum ditentukan akan tetap berstatus `[NEEDS USER INPUT]`.

1. **Inspeksi dan Sinkronisasi Awal**: Baca `AGENTS.md`, `CONTEXT_SKRIPSI.txt`, dan jalankan `python AI_program/scripts/sync_context.py --status`.
2. **Mode Penulisan & Live Word**: Pilih prompt dari [CHEATSHEET_PROMPT.md](CHEATSHEET_PROMPT.md) atau gunakan skill `.agents/skills/` (diagram menggunakan Auto-SVG v4.0 / `drawio` MCP, revisi Word langsung menggunakan `word-mcp-live` dan `docx_sync.py`).
3. **Audit & Rilis Terkunci**: Jalankan `python AI_program/scripts/qa_audit.py` dan ekspor final melalui `python AI_program/scripts/release_final.py`.

---

## 🔄 7 Mode Kerja AI Agent

| Mode | Fokus Pekerjaan | Acuan Utama |
|---|---|---|
| **`AUDIT`** | Memeriksa kelengkapan berkas, istilah, dan format naskah | [AGENTS.md](AGENTS.md) |
| **`RESEARCH`** | Mencari dan memvalidasi literatur jurnal ilmiah | [REFERENSI/index.md](REFERENSI/index.md) & [SOP_REFERENSI.md](SOP/SOP_REFERENSI.md) |
| **`WRITING`** | Menyusun draf per-subbab dengan alur deduktif/induktif formal | [SOP_PENULISAN](SOP/AI_AGENTS_SOP_PEDOMAN_SKRIPSI_ALMUSLIM.md) |
| **`DIAGRAM`** | Merancang ERD, Flowchart, dan UML monokrom (*Diagram-as-Code*) | [SOP/SOP_DIAGRAM.md](SOP/SOP_DIAGRAM.md) |
| **`DOCUMENT`** | Menata tata letak naskah ke template Word resmi | [template_skripsi_almuslim.docx](AI_program/working/template_skripsi_almuslim.docx) |
| **`QA`** | Audit 10 aspek kualitas, anti-slop, dan deteksi tag tertinggal | [AGENTS.md](AGENTS.md) (Bagian 17) |
| **`FINALIZATION`** | Ekspor naskah final siap serah ke direktori rilis | [OUTPUT/](OUTPUT/) |

---

## 📐 Standar Dokumen & Diagram

* **Tipografi & Margin**: Kertas A4 (80 gram), Margin Kiri 4 cm, Atas 4 cm, Kanan 3 cm, Bawah 3 cm. Font *Times New Roman* 12 pt, **Spasi 1.5**, Justified.
* **Ketebalan Halaman**: Minimal **80 halaman (lembar)** naskah utama skripsi (BAB I s.d. BAB V), maksimal fleksibel sesuai tingkat kerumitan sistem dan data.
* **Sistem Penomoran Halaman**:
  - Bagian Awal: Angka Romawi kecil (`i, ii, iii...`) di tengah bawah.
  - Bagian Utama: Angka Arab (`1, 2, 3...`) di kanan atas, kecuali halaman pertama setiap BAB berada di tengah bawah.
* **Auto-SVG Diagram Engine Monokrom**: Seluruh diagram teknis diprogram menggunakan **React Flow + Dagre/ELK.js (`.flow.json`)**, **Graphviz (`.dot`)**, atau **D2 (`.d2`)** dan dirender otomatis menjadi **vektor SVG murni (`.svg`)** bergaris hitam presisi, latar putih bersih, tanpa bayangan (*shadow*), serta bebas warna dekoratif.

---

## 📜 Kepatuhan Regulasi Akademik
Template workspace ini dirancang mematuhi:
- **Permendikbudristek No. 39 Tahun 2021** tentang Integritas Akademik dalam Menghasilkan Karya Ilmiah.
- **Pedoman Penulisan Skripsi Program Sarjana (S1)** Fakultas Ilmu Komputer, Universitas Almuslim.
- **Pedoman Umum Ejaan Bahasa Indonesia (PUEBI) / EYD Edisi V**.

---

<p align="center">
  <i>Dikembangkan untuk mewujudkan penelitian akademik yang berintegritas, terstruktur, dan akuntabel.</i>
</p>
