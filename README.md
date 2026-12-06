<div align="center">

# AI Thesis Workspace

**Non-Destructive Hybrid Live-Word & Anti-Hallucination Academic Thesis Engine (v4.0)**

*Mendampingi mahasiswa Informatika menyusun, menyunting secara live di Microsoft Word, mengaudit, dan memfinalisasi naskah skripsi yang sah (human-authored) tanpa fabrikasi data, tanpa sitasi palsu, dan tanpa menimpa editan manual maupun komentar dosen.*

[![CI Tests](https://github.com/skimatt/ai-thesis-workspace/actions/workflows/ci.yml/badge.svg)](https://github.com/skimatt/ai-thesis-workspace/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/Version-4.0.0-6e5494.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab.svg)](pyproject.toml)
[![Node.js](https://img.shields.io/badge/Node.js-18%2B-339933.svg)](AI_program/diagram_engine/package.json)
[![MCP Ready](https://img.shields.io/badge/MCP-Word%20Live%20%7C%20Draw.io%20%7C%20Mendeley-ff6f00.svg)](MCP_TOOLKIT_GUIDE.md)
[![Academic Integrity](https://img.shields.io/badge/Integrity-Permendikbudristek%2039%2F2021-0052cc.svg)](SOP/AI_AGENTS_WRITING_INTEGRITY_HUMAN_AUTHORED_SOP.md)

[Instalasi Cepat](#-instalasi-cepat) · [Arsitektur](#%EF%B8%8F-arsitektur-hybrid-live-word) · [Galeri Output](#-galeri-pratinjau-diagram-auto-svg) · [Alur Kerja](#-alur-kerja-hybrid-4-tahap) · [Toolkit CLI](#-referensi-cli-toolkit) · [Lisensi](#-lisensi)

</div>

---

## Mengapa AI Thesis Workspace?

| Aspek | Prompt Chat Biasa | Compiler Satu-Arah (MD → DOCX) | **AI Thesis Workspace v4.0 (Hybrid)** |
|---|---|---|---|
| **Editan Manual & Komentar Dosen di Word** | Copy-paste manual berisiko merusak layout | ❌ Tertimpa habis saat kompilasi ulang | ✅ **Deteksi Diff + Tarik Komentar & Track Changes (`docx_sync.py` + `word-mcp-live`)** |
| **Integritas Data & Sitasi** | Rawan halusinasi angka & referensi fiktif | ⚠️ Bergantung disiplin manual | ✅ **4 Pilar Anti-Halusinasi + *Single Source of Truth* + Quality Gate v3.0** |
| **Tata Letak & Persamaan** | Format berantakan saat disalin ke Word | ✅ A4 (4-4-3-3), OMML, Open Table | ✅ **2-Pass Native TOC, OMML, Tabel 3 Garis `<= 14.0 cm`, & Restyle In-Place** |
| **Diagram & Grafik Teknis** | Kode mentah / gambar warna-warni non-baku | ⚠️ Render terpisah | ✅ **Auto-SVG Monokrom (`ELK.js`/`Dagre`/`Graphviz`) + Grafik 300 DPI + Draw.io MCP** |
| **Kontrol Rilis Akhir** | Tidak ada gerbang validasi | ⚠️ Ekspor manual tanpa blokir | ✅ **Hard Release Gate (`release_final.py`) menolak ekspor jika QA != `PASSED`** |

---

## ⚙️ Arsitektur Hybrid Live-Word

```mermaid
flowchart TB
  CTX["CONTEXT_SKRIPSI.txt & config/*.yaml"] -->|"sync_context.py (2-arah)"| DRAFT["drafts/00..08 (*.md)"]
  REF["REFERENSI/reference_registry.yaml"] -->|"sync_references.py"| DP["index.md, .bib, & 07_DAFTAR_PUSTAKA.md"]
  MND["Mendeley MCP & Literature Skills"] --> REF
  DIAG["render_academic_diagrams.py & render_charts.py"] -->|"SVG / 300 DPI PNG"| DRAFT
  DRW["Draw.io MCP (@drawio/mcp)"] --> DIAG
  DRAFT -->|"build_skripsi.py --bootstrap (Sekali)"| DOCX["workspace/skripsi_aktif.docx"]
  DOCX <-->|"word-mcp-live (Track Changes + Undo)"| WORD["Microsoft Word Desktop"]
  DOCX -->|"docx_sync.py diff / pull / snapshot"| DRAFT
  DRAFT -->|"qa_audit.py v3.0"| GATE{"Quality Gate PASSED?"}
  DOCX --> GATE
  GATE -->|"Ya (release_final.py)"| OUT["OUTPUT/SKRIPSI_FINAL_*.docx & .pdf"]
```

---

## ✨ 6 Keunggulan Utama

1. **4 Pilar Anti-Halusinasi & *Single Source of Truth***
   - **DO NOT INVENT**, **NO SOURCE NO CLAIM**, **NO DATA NO RESULT**, dan **NO APPROVAL NO STRUCTURAL CHANGE**.
   - [sync_context.py](AI_program/scripts/sync_context.py) menjaga konsistensi dua arah antara [CONTEXT_SKRIPSI.txt](CONTEXT_SKRIPSI.txt) dan [config/thesis.yaml](config/thesis.yaml).
   - [sync_references.py](AI_program/scripts/sync_references.py) menghasilkan [REFERENSI/index.md](REFERENSI/index.md), [bibliography.bib](REFERENSI/bibliography.bib), dan [07_DAFTAR_PUSTAKA.md](drafts/07_DAFTAR_PUSTAKA.md) (format Harvard alfabetis) khusus dari sumber berstatus `VERIFIED`/`USED`.
2. **Sinkronisasi Word 2-Arah Non-Destruktif**
   - [docx_sync.py](AI_program/scripts/docx_sync.py) membaca `workspace/skripsi_aktif.docx` secara aman meski file sedang terbuka di Word, mengekstrak **Komentar Dosen** (`word/comments.xml`), **Track Changes** (`<w:ins>`/`<w:del>`), serta melakukan *structural diff* terhadap snapshot terakhir dan *reverse sync* (`pull`) ke `drafts/*.md`.
   - Terintegrasi dengan **`word-mcp-live`** agar AI menyunting titik spesifik secara *live* di Word dengan dukungan `Ctrl+Z` (*Per-Action Undo*).
3. **Master Compiler Word 2-Pass Presisi**
   - [build_skripsi.py](AI_program/scripts/build_skripsi.py) menegakkan kertas A4, margin `4-4-3-3 cm`, *Times New Roman* `12 pt` (judul BAB `14 pt Bold`), spasi `1.5`, 13 halaman awal baku, penomoran halaman Romawi–Arab dinamis, konversi `$$...$$` ke *native* Office Math (OMML), pemindaian nomor halaman PDF aktual (Pass 1 → Pass 2), dan **Proteksi Anti-Timpa**.
4. **Auto-SVG Monochrome Diagram & 300 DPI Chart Engine**
   - [render_academic_diagrams.py](AI_program/scripts/render_academic_diagrams.py) dan [render.mjs](AI_program/diagram_engine/render.mjs) memproduksi vektor `.svg` hitam-putih presisi untuk **Use Case** (`«subsystem»`), **Chen ERD**, **DFD Level 0 & Level 1**, **Activity Swimlane**, **Flowchart ANSI/ISO**, dan **Arsitektur Sistem** (`ELK.js`, `Dagre`, `@viz-js/viz` WASM, & D2).
   - [render_charts.py](AI_program/scripts/render_charts.py) menghasilkan grafik hasil pengujian 300 DPI berarsir monokrom siap cetak, dan [table_styler.py](AI_program/scripts/table_styler.py) menata **Tabel Tiga Garis Terbuka** (`<= 14.0 cm`) termasuk fungsi `restyle_all_tables_in_docx()`.
5. **5 Antigravity Workspace Skills & Optimasi `AGENTS.md`**
   - Prosedur per-mode dimuat *on-demand* dari `.agents/skills/` sehingga [AGENTS.md](AGENTS.md) tetap ringkas (`< 23 KB`) dan 100% termuat tanpa terpotong.
6. **Quality Gate v3.0 & Hard Release Gate**
   - [qa_audit.py](AI_program/scripts/qa_audit.py) memeriksa seluruh placeholder `[...]`, sitasi Harvard kurung & naratif, larangan gaya IEEE `[1]`, *orphan bibliography* 2 arah, *anti-bullet* 4 tingkat, aset gambar, ketebalan minimal **80 halaman**, serta memperbarui [progress.json](AI_program/logs/progress.json).
   - [release_final.py](AI_program/scripts/release_final.py) menolak ekspor ke `OUTPUT/` apabila audit belum `PASSED`.

---

## 🖼️ Galeri Pratinjau Diagram Auto-SVG

Seluruh diagram di bawah ini dirender otomatis secara deterministik ke vektor `.svg` monokrom mengikuti galeri acuan di [ASSETS/DIAGRAM/STANDARD_EXAMPLES/](ASSETS/DIAGRAM/STANDARD_EXAMPLES/):

| Use Case Diagram (`ELK.js`) | ERD Notasi Peter Chen (`Graphviz`) |
| :---: | :---: |
| <img src="ASSETS/DIAGRAM/GENERATED_TESTS/test_use_case.svg" alt="Use Case Diagram" width="380"/> | <img src="ASSETS/DIAGRAM/GENERATED_TESTS/test_chen_erd.svg" alt="Chen ERD" width="380"/> |
| **DFD Konteks Level 0 (`Graphviz`)** | **Flowchart Algoritma (`Dagre`)** |
| <img src="ASSETS/DIAGRAM/GENERATED_TESTS/test_dfd_konteks.svg" alt="DFD Konteks" width="380"/> | <img src="ASSETS/DIAGRAM/GENERATED_TESTS/test_flowchart_dagre.svg" alt="Flowchart Algoritma" width="380"/> |

---

## ⚡ Instalasi Cepat

### Prasyarat
- **Python 3.11+**
- **Node.js 18+**
- **Windows + Microsoft Word** *(wajib untuk konversi OMML/PDF via COM dan Live Word MCP; seluruh modul inti non-COM berjalan lintas-platform di Linux/macOS)*

### 1. Clone & Pasang Dependensi
```bash
git clone https://github.com/skimatt/ai-thesis-workspace.git
cd ai-thesis-workspace

# Pasang dependensi Python
pip install -r requirements.txt

# Pasang dependensi Node.js Auto-SVG & @drawio/mcp
npm --prefix AI_program/diagram_engine ci

# Inisialisasi proyek & isi metadata awal secara interaktif
python new_project.py --interactive
```

### 2. Integrasi MCP untuk Antigravity Desktop (Opsional namun Direkomendasikan)
Pasang `word-mcp-live` secara terisolasi dengan `uv`, lalu daftarkan server `word`, `drawio`, dan `mendeley` mengikuti panduan lengkap di [MCP_TOOLKIT_GUIDE.md](MCP_TOOLKIT_GUIDE.md).

---

## 🔄 Alur Kerja Hybrid 4-Tahap

1. **Tahap 1 — Kunci Konteks & Verifikasi Pustaka**
   - Lengkapi parameter riset pada [CONTEXT_SKRIPSI.txt](CONTEXT_SKRIPSI.txt) dan jalankan `python AI_program/scripts/sync_context.py --sync`.
   - Kumpulkan literatur asli (PDF/DOI) ke `REFERENSI/pdf/`, catat via `sync_references.py add`, lalu jalankan `sync_references.py sync`.
   - Salin prompt sinkronisasi awal dari [Chatpertama.txt](Chatpertama.txt) ke sesi chat AI baru.
2. **Tahap 2 — Penulisan Modular & Bootstrap Awal (Sekali Saja)**
   - Susun draf per-subbab di `drafts/00_BAGIAN_AWAL.md` s.d. `08_DAFTAR_RIWAYAT_HIDUP.md` menggunakan prompt dari [CHEATSHEET_PROMPT.md](CHEATSHEET_PROMPT.md).
   - Cetak `workspace/skripsi_aktif.docx` beserta *snapshot baseline*-nya satu kali:
     ```bash
     python AI_program/scripts/build_skripsi.py --bootstrap
     ```
3. **Tahap 3 — Kolaborasi Live di Microsoft Word (Non-Destruktif)**
   - Setelah Anda atau Dosen Pembimbing menyunting/memberi komentar di Word, jalankan:
     ```bash
     python AI_program/scripts/docx_sync.py diff workspace/skripsi_aktif.docx
     python AI_program/scripts/docx_sync.py pull workspace/skripsi_aktif.docx
     ```
   - Minta agent menyunting paragraf/tabel tertentu langsung lewat **Word Live MCP (`word_live_*`)** dengan *Track Changes* aktif, lalu simpan baseline baru via `docx_sync.py snapshot`.
4. **Tahap 4 — Pre-Flight Quality Gate & Rilis Terkunci**
   - Jalankan `python AI_program/scripts/qa_audit.py` hingga berstatus `PASSED`, lalu ekspor paket final via `python AI_program/scripts/release_final.py` ke `OUTPUT/SKRIPSI_FINAL_[NAMA]_[TAHUN].docx` & `.pdf`.

---

## 🏫 Dukungan Multi-Kampus (6 BAB vs 5 BAB)

Secara default, workspace ini mengikuti standar **6 BAB FIKOM Universitas Almuslim** (`structure_type: "6_BAB_FIKOM"`). Untuk menyesuaikan ke kampus lain dengan struktur **5 BAB Nasional (APTIKOM)**, cukup ubah [config/chapters.yaml](config/chapters.yaml) (gabungkan Bab 4 menjadi *Hasil dan Pembahasan*, Bab 5 menjadi *Penutup*, set `enabled: false` pada Bab 6) serta sesuaikan margin/spasi pada [config/document.yaml](config/document.yaml).

---

## 🗂️ Struktur Direktori

```text
ai-thesis-workspace/
├── AGENTS.md                       # Master Governance v4.0 (< 23 KB, termuat utuh)
├── CONTEXT_SKRIPSI.txt             # Parameter riset terkunci (sinkron <-> config/thesis.yaml)
├── konteks.txt                     # Pointer resmi ke CONTEXT_SKRIPSI.txt
├── CHEATSHEET_PROMPT.md            # Katalog prompt siap pakai per mode & per BAB
├── Chatpertama.txt / chatkedua.txt # Prompt inisiasi sesi & master execution prompt
├── MCP_TOOLKIT_GUIDE.md            # Panduan konfigurasi MCP (word-mcp-live, @drawio/mcp, mendeley)
├── new_project.py                  # Inisialisasi proyek 1-klik & cek kesiapan environment/MCP
├── requirements.txt / pyproject.toml
├── LICENSE / CITATION.cff / CHANGELOG.md / CONTRIBUTING.md / CODE_OF_CONDUCT.md / SECURITY.md
│
├── .github/                        # GitHub Actions CI & Issue/PR Templates
├── .agents/skills/                 # 5 Antigravity Workspace Skills (progressive disclosure)
├── config/                         # Konfigurasi deklaratif (thesis.yaml, document.yaml, chapters.yaml)
├── drafts/                         # Naskah modular Markdown (00_BAGIAN_AWAL s.d. 08_DAFTAR_RIWAYAT_HIDUP)
├── workspace/                      # skripsi_aktif.docx, builds/, previews/, reports/
├── AI_program/
│   ├── diagram_engine/             # Node.js Auto-SVG Engine (ELK.js, Dagre, @viz-js/viz, @drawio/mcp)
│   ├── scripts/                    # 11 skrip inti (sync, docx_sync, build, diagram, charts, QA, release)
│   ├── working/                    # template_skripsi_almuslim.docx & .snapshots/
│   ├── tests/                      # Unit & integration tests (unittest)
│   └── logs/ & temp/               # State progress.json & cache internal
├── ASSETS/                         # logo_umuslim.jpg, DIAGRAM/ (STANDARD_EXAMPLES & GENERATED_TESTS), SCREENSHOOT/
├── CONTOH_SKRIPSI/                 # Contoh rujukan anatomi dokumen (Contoh_skripsi.docx & .pdf)
├── OUTPUT/                         # Produk final lolos Quality Gate (SKRIPSI_FINAL_*.docx & .pdf)
├── REFERENSI/                      # reference_registry.yaml, index.md, bibliography.bib, & pdf/
└── SOP/                            # INDEX_SOP.md, Pedoman Almuslim, Integrity, Diagram, Referensi
```

---

## 🛠️ Referensi CLI Toolkit & 7 Mode Kerja

| Skrip (`AI_program/scripts/`) | Perintah Utama | Fungsi |
|---|---|---|
| `sync_context.py` | `python AI_program/scripts/sync_context.py --sync` | Sinkronisasi 2-arah `CONTEXT_SKRIPSI.txt` ↔ `thesis.yaml` |
| `sync_references.py` | `python AI_program/scripts/sync_references.py sync` | Generate `index.md`, `.bib`, & `07_DAFTAR_PUSTAKA.md` dari registry |
| `docx_sync.py` | `python AI_program/scripts/docx_sync.py diff` | Deteksi editan manual, komentar dosen, *Track Changes*, & `pull` |
| `build_skripsi.py` | `python AI_program/scripts/build_skripsi.py --bootstrap` | Kompilator Word 2-Pass + OMML dengan proteksi anti-timpa |
| `render_diagram.py` | `python AI_program/scripts/render_diagram.py --all` | Render massal `.flow.json`/`.dot`/`.d2` → `.svg` monokrom |
| `render_academic_diagrams.py` | `python AI_program/scripts/render_academic_diagrams.py` | Use Case, Chen ERD, DFD 0/1, Swimlane, Flowchart, Arsitektur |
| `render_charts.py` | Import di skrip BAB IV/V | Grafik evaluasi & perangkingan 300 DPI monokrom berarsir |
| `table_styler.py` | `restyle_all_tables_in_docx(path)` | Tabel 3 garis terbuka `<= 14.0 cm` secara *in-place* |
| `qa_audit.py` | `python AI_program/scripts/qa_audit.py` | Audit Quality Gate v3.0 & auto-update `progress.json` |
| `release_final.py` | `python AI_program/scripts/release_final.py` | Ekspor terkunci ke `OUTPUT/` hanya jika QA `PASSED` |

**7 Mode Kerja Agent**: `AUDIT` · `RESEARCH` · `WRITING` · `DIAGRAM` · `DOCUMENT` · `QA` · `FINALIZATION` (detail prosedur per-mode tersedia pada `.agents/skills/*/SKILL.md`).

---

## 🧪 Pengujian

```bash
python -m unittest discover -s AI_program/tests -p "test_*.py" -v
```

---

## 🤝 Kontribusi & Sitasi

Kontribusi sangat terbuka! Silakan baca [CONTRIBUTING.md](CONTRIBUTING.md) dan [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) sebelum mengirim *Pull Request*.  
Jika Anda memanfaatkan kerangka kerja atau skrip di repositori ini dalam penelitian atau bimbingan akademik, Anda dapat mengutipnya menggunakan metadata pada [CITATION.cff](CITATION.cff) (tombol **"Cite this repository"** di GitHub).

---

## 📄 Lisensi

Repositori ini dilisensikan di bawah **[MIT License](LICENSE)** — bebas digunakan, dimodifikasi, dan diadaptasi untuk keperluan akademik maupun riset.
