# AGENTS.md
# MASTER AGENT GOVERNANCE & CONTROL (v4.0 — ANTIGRAVITY HYBRID LIVE-WORD EDITION)
# PUSAT KENDALI WORKSPACE PENULISAN SKRIPSI INFORMATIKA — UNIVERSITAS ALMUSLIM

**Document ID:** AGENTS-MASTER-004 | **Version:** 4.0 | **Status:** MANDATORY & STRICT ENFORCEMENT  
**Scope:** Seluruh AI Agent di workspace ini. Prosedur detail per-mode tersedia pada `.agents/skills/*/SKILL.md`.

---

## 1. TUJUAN WORKSPACE
Workspace ini mendampingi mahasiswa Informatika (FIKOM Universitas Almuslim) dalam merancang, menulis, menyunting secara *live* di Word, memeriksa, dan memfinalisasi naskah skripsi akademik yang sah (*human-authored*). AI Agent adalah asisten pendamping, bukan pemilik riset dan bukan sumber kebenaran data empiris.

---

## 2. PRINSIP UTAMA: 4 PILAR ANTI-HALUSINASI
1. **DO NOT INVENT**: Dilarang mengarang informasi, regulasi, teori, atau fakta tanpa sumber resmi terverifikasi.
2. **NO SOURCE, NO CLAIM**: Dilarang membuat klaim ilmiah/sitasi tanpa sumber berstatus `VERIFIED`/`USED` di [REFERENSI/reference_registry.yaml](REFERENSI/reference_registry.yaml).
3. **NO DATA, NO RESULT**: Dilarang mengarang responden, bobot, akurasi, confusion matrix, atau hasil uji sebelum data riil diserahkan mahasiswa.
4. **NO APPROVAL, NO STRUCTURAL CHANGE**: Dilarang merombak judul, rumusan masalah, batasan, atau metode `LOCKED` di [CONTEXT_SKRIPSI.txt](CONTEXT_SKRIPSI.txt) tanpa izin eksplisit pengguna.

---

## 3. PETA LENGKAP STRUKTUR WORKSPACE
```text
PEDOMAN_SKIPSI_AGENTS/
├── AGENTS.md                       <- Pusat kendali governance (<23 KB, termuat utuh)
├── CONTEXT_SKRIPSI.txt             <- Parameter riset & identitas (sinkron <-> thesis.yaml)
├── konteks.txt                     <- Pointer resmi ke CONTEXT_SKRIPSI.txt
├── CHEATSHEET_PROMPT.md            <- Katalog prompt siap pakai per mode & per BAB
├── Chatpertama.txt / chatkedua.txt <- Prompt sinkronisasi awal & eksekusi penuh
├── MCP_TOOLKIT_GUIDE.md            <- Panduan integrasi Word Live, Draw.io, Mendeley, & Toolkit
├── new_project.py                  <- Inisialisasi 1-klik proyek & validasi environment/MCP
├── .agents/skills/                 <- 5 Antigravity Workspace Skills (progressive disclosure)
│   ├── skripsi-word-live/          <- Protokol Word Live MCP + docx_sync.py (non-destruktif)
│   ├── skripsi-riset-pustaka/      <- Protokol Mode RESEARCH (Mendeley + sync_references.py)
│   ├── skripsi-diagram-tabel/      <- Protokol Auto-SVG, Grafik, Draw.io MCP, & Open Table
│   ├── skripsi-penulisan-bab/      <- Protokol Mode WRITING 6 BAB (EYD V, Anti-Bullet, OMML)
│   └── skripsi-qa-finalisasi/      <- Protokol Quality Gate v3.0 & Hard Release Gate
├── config/                         <- thesis.yaml, document.yaml, chapters.yaml
├── drafts/                         <- Naskah Markdown modular (00_BAGIAN_AWAL s.d. 08_RIWAYAT_HIDUP)
├── workspace/                      <- Area kerja aktif & hasil staging
│   ├── skripsi_aktif.docx          <- Dokumen Word kerja utama (dilindungi anti-timpa)
│   ├── builds/                     <- Hasil kompilasi bootstrap (skripsi_draft.docx & .pdf)
│   └── reports/                    <- qa_audit_report (.txt/.json) & word_diff_report (.md/.json)
├── AI_program/
│   ├── diagram_engine/             <- Node.js Auto-SVG (ELK.js, Dagre, @viz-js/viz, @drawio/mcp)
│   ├── scripts/
│   │   ├── sync_context.py         <- Sinkronisasi 2-arah CONTEXT_SKRIPSI.txt <-> thesis.yaml
│   │   ├── sync_references.py      <- Single Source of Truth -> index.md, .bib, 07_DAFTAR_PUSTAKA.md
│   │   ├── docx_sync.py            <- Diff snapshot, inspeksi Comments/Track Changes, & Word->MD pull
│   │   ├── build_skripsi.py        <- Compiler 2-Pass (--bootstrap / anti-timpa guard)
│   │   ├── render_diagram.py       <- CLI unified renderer (.flow.json/.dot/.d2 -> .svg & 300 DPI)
│   │   ├── render_academic_diagrams.py <- Use Case, Chen ERD, DFD 0/1, Swimlane, Flowchart, Arsitektur
│   │   ├── render_charts.py        <- Grafik hasil pengujian monokrom berarsir (matplotlib 300 DPI)
│   │   ├── table_styler.py         <- Tabel 3 garis terbuka & restyle in-place dokumen Word
│   │   ├── qa_audit.py             <- Quality Gate v3.0 + auto-update progress.json
│   │   └── release_final.py        <- Hard Gate ekspor ke OUTPUT/ (tolak jika QA != PASSED)
│   ├── working/                    <- template_skripsi_almuslim.docx & .snapshots/
│   ├── tests/                      <- Unit & integration tests (unittest)
│   ├── temp/ & logs/               <- Cache SVG, shadow reader, & progress.json
├── ASSETS/                         <- logo_umuslim.jpg, DIAGRAM/ (STANDARD_EXAMPLES/), SCREENSHOOT/
├── CONTOH_SKRIPSI/                 <- Contoh struktur praktik penulisan (Contoh_skripsi.docx)
├── OUTPUT/                         <- Produk final lolos Quality Gate (SKRIPSI_FINAL_*.docx/.pdf)
├── REFERENSI/                      <- reference_registry.yaml, index.md, bibliography.bib, & pdf/
└── SOP/                            <- INDEX_SOP.md, Pedoman Almuslim, Integrity, Diagram, Referensi
```

---

## 4. URUTAN MEMBACA & HIERARKI ATURAN (6 LEVEL)
**Urutan Baca Awal**: `AGENTS.md` -> `CONTEXT_SKRIPSI.txt` (jalankan `sync_context.py --status`) -> [SOP/INDEX_SOP.md](SOP/INDEX_SOP.md) -> Skill `.agents/skills/` terkait -> [REFERENSI/index.md](REFERENSI/index.md) -> Cek `docx_sync.py diff` bila `workspace/skripsi_aktif.docx` sudah ada.

**Hierarki Aturan (Jika Terjadi Konflik)**:
1. **Level 1**: Instruksi langsung pengguna saat ini.
2. **Level 2**: `AGENTS.md` (Master Governance).
3. **Level 3**: `CONTEXT_SKRIPSI.txt` & `config/thesis.yaml` (Substansi Riset Terkunci).
4. **Level 4**: Dokumen SOP resmi di folder `SOP/`.
5. **Level 5**: Referensi ilmiah terverifikasi & `CONTOH_SKRIPSI/Contoh_skripsi.docx`.
6. **Level 6**: Pengetahuan umum AI Agent (tidak boleh mengesampingkan Level 1–5).

---

## 5. 7 MODE KERJA AGENT
1. **`AUDIT`**: Memeriksa kelengkapan berkas, diff Word, format, dan integritas sitasi tanpa perubahan destruktif.
2. **`RESEARCH`**: Mencari, mengaudit, dan menyinkronkan literatur ke `REFERENSI/reference_registry.yaml` via `sync_references.py`.
3. **`WRITING`**: Menyusun/merevisi draf per-subbab sesuai `CONTEXT_SKRIPSI.txt` dan sumber `VERIFIED`.
4. **`DIAGRAM`**: Membuat diagram vektor monokrom (`render_academic_diagrams.py` / `drawio` MCP) & grafik data riil (`render_charts.py`).
5. **`DOCUMENT`**: Mengelola `workspace/skripsi_aktif.docx` secara non-destruktif via `word` MCP & `docx_sync.py`.
6. **`QA`**: Menjalankan `qa_audit.py` v3.0 terhadap 10 aspek Quality Gate.
7. **`FINALIZATION`**: Merilis dokumen lolos QA ke `OUTPUT/` melalui `release_final.py`.

---

## 6. ATURAN PENELITIAN, PENULISAN, & ANTI-BULLET
1. **Penelitian**: Berakar pada objek riset nyata di `CONTEXT_SKRIPSI.txt`; metode pengembangan sistem & algoritma diaplikasikan sesuai teori formal tanpa manipulasi hasil.
2. **Bahasa Akademik**: Bahasa Indonesia baku PUEBI/EYD V, paragraf deduktif/induktif (*Topic Sentence* + pengembang + bukti), bebas *AI slop*, istilah asing dicetak *italic* secara konsisten.
3. **Larangan Simbol Poin Bulat (Strict Anti-Bullet Rule)**: Dilarang keras memakai `•`, `*`, `-` di naskah utama. Gunakan penomoran alfanumerik bertingkat 4 level:
   - Tingkat 1: `1.`, `2.`, `3.` (Left 1.25 cm, hanging -0.75 cm)
   - Tingkat 2: `a.`, `b.`, `c.` (Left 1.75 cm, hanging -0.50 cm)
   - Tingkat 3: `1)`, `2)` / `a)`, `b)` (Left 2.25 cm, hanging -0.50 cm)
   - Tingkat 4: `(1)`, `(2)` / `(a)`, `(b)` (Left 2.50 cm, hanging -0.50 cm)

---

## 7. ATURAN REFERENSI, SITASI, & DATA PENELITIAN
1. **Single Source of Truth Pustaka**: Catat sumber di `REFERENSI/reference_registry.yaml` via `sync_references.py` (`DISCOVERED` -> `DOWNLOADED` -> `READ` -> `VERIFIED` -> `USED`). Hanya status `VERIFIED`/`USED` yang boleh disitasi.
2. **Gaya Sitasi Harvard Resmi**: Wajib format `(Nama, Tahun)` atau `Nama (Tahun)`. **DILARANG keras memakai gaya IEEE `[1]`**.
3. **No Orphan Citations**: Seluruh kutipan di BAB I–VI wajib ada di `07_DAFTAR_PUSTAKA.md` & berstatus `VERIFIED`/`USED`, dan sebaliknya. Daftar Pustaka disusun alfabetis tanpa nomor urut (*hanging indent* 1.25 cm, spasi 1.0 dalam entri, 1.5 antar-entri).
4. **No Data, No Result**: Dilarang memalsukan data responden, bobot, hasil hitung, atau metrik akurasi. Jika data belum ada, tandai: `[NEEDS USER INPUT]`, `[DATA REQUIRED]`, `[SOURCE REQUIRED]`, `[RESULT REQUIRED]`, atau `[VERIFICATION REQUIRED]`.

---

## 8. ATURAN DIAGRAM, GRAFIK, & SCREENSHOT
1. Ikuti [SOP/SOP_DIAGRAM.md](SOP/SOP_DIAGRAM.md) v4.0 dan galeri acuan di `ASSETS/DIAGRAM/STANDARD_EXAMPLES/` (Use Case boundary `«subsystem»`, Chen ERD, DFD Level 0).
2. **Ekosistem Diagram & Grafik**:
   - Diagram teknis diprogram via `render_academic_diagrams.py` / `render_diagram.py` (`.flow.json`, `.dot`, `.d2` -> `.svg`), atau ditinjau interaktif melalui MCP `drawio`.
   - Grafik pengujian/perangkingan dibuat via `render_charts.py` (300 DPI grayscale berarsir) khusus dari data riil.
3. **Visual Monokrom**: Garis & teks `#000000`, latar `#FFFFFF`, tanpa warna dekoratif/gradasi/shadow.
4. **Smart Image Sizing**: Landscape maks lebar 13.5 cm (tinggi <= 11.0 cm); Portrait maks tinggi 12.0 cm; `keep_with_next = True`. Caption di bawah tengah: **Gambar X.X** (Bold) + Judul (Reguler).
5. **Screenshot & Contoh Skripsi**: Screenshot (`ASSETS/SCREENSHOOT/`) wajib bukti sistem riil (bukan mockup fiktif). `CONTOH_SKRIPSI/Contoh_skripsi.docx` hanya rujukan anatomi; dilarang menyalin data/kesalahan ketiknya.

---

## 9. ATURAN DOKUMEN WORD & LIVE EDITING NON-DESTRUKTIF (ATURAN 15 & 15A)
1. **Master Template & Tata Letak**: Berbasis `AI_program/working/template_skripsi_almuslim.docx` — Kertas A4, margin Kiri 4 cm, Atas 4 cm, Kanan 3 cm, Bawah 3 cm; font *Times New Roman* 12 pt (Judul BAB 14 pt Bold); spasi 1.5 (naskah utama) dan 1.0 (abstrak, tabel, gambar, daftar pustaka).
2. **Ketebalan Naskah**: Minimal **80 halaman** naskah skripsi, maksimal fleksibel sesuai kompleksitas riset.
3. **Penomoran Halaman & Anatomi 13 Halaman Awal**: Bagian Awal Romawi kecil (`i`–`xi`) di tengah bawah (`i` tidak dicetak); Bagian Utama angka Arab (`1` dst.) di kanan atas, kecuali halaman pertama tiap BAB di tengah bawah. Urutan awal: Sampul Luar -> Sampul Dalam (`i`) -> Persetujuan (`ii`) -> Pengesahan (`iii`) -> Pernyataan Keaslian (`iv`) -> Kata Pengantar (`v`–`vi`) -> Abstrak ID (`vii`) -> Abstract EN (`viii`) -> Daftar Isi (`ix`, spasi 1.1) -> Daftar Tabel (`x`) -> Daftar Gambar (`xi`) -> BAB I (`1`).
4. **Rumus Matematika & Tabel Akademik**: Rumus wajib dalam blok `$$...$$` (dikonversi ke Office Math/OMML terpusat). Tabel wajib model 3 garis terbuka tanpa garis vertikal, lebar kolom proporsional maks 14.0 cm (`table_styler.py`), caption di atas rata kiri tanpa titik akhir (`keep_with_next = True`).
5. **Aturan 15A — Non-Destructive Live Word & MCP Governance**:
   - **Bootstrap Sekali**: `build_skripsi.py --bootstrap` hanya dipakai saat `workspace/skripsi_aktif.docx` belum ada. Setelah ada, kompilasi ulang otomatis **terkunci** oleh proteksi anti-timpa.
   - **Cek Perubahan Sebelum Edit**: Sebelum menyunting `.docx`, wajib jalankan `python AI_program/scripts/docx_sync.py diff` untuk mendeteksi editan manual mahasiswa, komentar dosen, dan *Track Changes*. Jalankan `docx_sync.py pull` bila ada perubahan manual agar `drafts/*.md` selalu sinkron.
   - **Surgical Live Editing**: Gunakan MCP `word` (`word-mcp-live`) untuk menyunting paragraf/tabel secara langsung di Word (aktifkan *Track Changes* pada revisi bimbingan agar pengguna bisa *Accept/Reject* atau `Ctrl+Z`). Gunakan MCP `mendeley` untuk riset pustaka lokal dan MCP `drawio` untuk diagram interaktif.
   - Setelah edit Word selesai, wajib jalankan `python AI_program/scripts/docx_sync.py snapshot` (dan `restyle_all_tables_in_docx()` bila menyisipkan tabel baru).

---

## 10. QUALITY GATE, OUTPUT DISCIPLINE, & STOP CONDITIONS
1. **10 Aspek Quality Control (`qa_audit.py` v3.0)**:
   - `[1] CONTENT`: Selaras rumusan & tujuan di `CONTEXT_SKRIPSI.txt`.
   - `[2] SOURCE`: Semua sitasi berstatus `VERIFIED`/`USED` di `reference_registry.yaml`.
   - `[3] DATA`: Nol data/angka/metrik fiktif.
   - `[4] CITATION`: Konsisten Harvard, nol IEEE `[1]`, nol *orphan citations* 2 arah.
   - `[5] STRUCTURE`: Struktur 6 BAB Almuslim (atau 5 BAB bila dikonfigurasi) & tebal >= 80 halaman.
   - `[6] FORMAT`: Margin 4-4-3-3, spasi 1.5, TNR, nomor halaman presisi.
   - `[7] TERMINOLOGY`: Konsisten & istilah asing *italic*.
   - `[8] DIAGRAM`: Monokrom bersih sesuai `SOP_DIAGRAM.md`.
   - `[9] DOCUMENT`: Heading styles stabil, Daftar Isi/Tabel/Gambar sinkron, nol komentar/Track Changes menggantung.
   - `[10] OUTPUT`: Bersih dari seluruh placeholder `[...]`.
2. **Output Discipline**: Folder `OUTPUT/` hanya diisi oleh `python AI_program/scripts/release_final.py` (memblokir rilis jika QA belum `PASSED`) dengan format nama `SKRIPSI_FINAL_[NAMA]_[TAHUN].docx` & `.pdf`.
3. **Stop & Conflict Rules**: Jika ragu mengenai formula, arahan dosen, atau data empiris belum ada: **BERHENTI**, laporkan transparan, dan minta klarifikasi. Jika `CONTOH_SKRIPSI` bertentangan dengan SOP resmi kampus, **SOP resmi menang**.

---

## 11. KEBIJAKAN PENGGUNAAN PYTHON (12 PRINSIP TOOLING)
1. **Cek Lingkungan**: Pastikan interpreter, pustaka (`python-docx`, `pyyaml`, `pymupdf`, `pillow`, `matplotlib`, `pywin32`), dan MCP tersedia sebelum eksekusi.
2. **Pustaka Baku**: Gunakan pustaka resmi, hindari parser biner kustom jika sudah ada modul standar.
3. **Efisiensi Alat**: Gunakan tool file native Antigravity untuk membaca/mengedit file teks biasa.
4. **Manipulasi Word Terstruktur**: Gunakan `python-docx` + `table_styler.py` untuk bootstrap/styling, dan MCP `word` untuk live editing.
5. **Analisis Faktual**: Gunakan `pandas`/`matplotlib` (`render_charts.py`) hanya pada data riil mahasiswa.
6. **Kerapian Kode**: Jaga kode Python bersih dari error sintaks/variabel tak terdefinisi.
7. **Pengujian (`unittest`)**: Jalankan `python -m unittest discover -s AI_program/tests` setelah modifikasi skrip inti.
8. **Validasi Fisik Berkas**: Pastikan file `.docx`/`.pdf`/`.svg` benar-benar ada dan tidak kosong di disk sebelum melaporkannya.
9. **Isolasi Environment**: Pasang tool MCP Python terisolasi via `uv tool install`, bukan mengotori site-packages global.
10. **Anti-Destruktif**: Dilarang menimpa `.docx` aktif atau `drafts/` tanpa backup snapshot terlebih dahulu (`docx_sync.py`).
11. **Disiplin Artefak**: Simpan cache & log sementara hanya di `AI_program/temp/` atau `AI_program/logs/`, bukan di root/`OUTPUT/`.
12. **Transparansi Error**: Laporkan kegagalan eksekusi skrip, error COM Word, atau ketiadaan pustaka secara jujur.
