# SOP PEMBUATAN DIAGRAM TEKNIS SKRIPSI INFORMATIKA
## STANDARISASI AUTO-SVG ENGINE (REACT FLOW + DAGRE/ELK.JS, GRAPHVIZ, D2) & VISUAL ZERO-DEFECT

**Document ID:** SOP-DIAGRAM-004  
**Version:** 4.0 (Auto-SVG Vector Pipeline & Multi-Layout Engine)  
**Status:** MANDATORY & STRICT ENFORCEMENT  
**Scope:** Seluruh AI Agent dan pembuatan diagram sistem, ERD, UML, DFD, flowchart, dan arsitektur pada naskah skripsi Informatika.  

---

## 1. TUJUAN DAN 5 PRINSIP UTAMA

SOP ini menetapkan standar teknis dan visual pembuatan diagram skripsi informatika agar **bebas cacat sintaks (*zero-defect*)**, **terbaca sempurna saat dicetak monokrom**, **ditata otomatis tanpa garis saling tumpang tindih**, **dirender langsung ke format vektor SVG murni (`.svg`)**, dan **merefleksikan sistem nyata tanpa komponen fiktif**.

```text
+-----------------------------------------------------------------------------------------+
| 1. ACCURATE    : Wajib sesuai arsitektur kode, basis data, dan modul faktual sistem.   |
| 2. MONOCHROME  : Garis hitam solid (#000000), teks hitam, latar dan bidang putih murni. |
| 3. AUTO-SVG    : Diprogram berbasis React Flow + Dagre/ELK.js (.flow.json), Graphviz   |
|                  (.dot), atau D2 (.d2) lalu dirender otomatis menjadi vektor SVG.      |
| 4. NO SHADOW   : Dilarang menggunakan warna dekoratif/gradasi, bayangan (shadow), 3D.   |
| 5. ACADEMIC    : Tipografi Times New Roman, ukuran proporsional (10-12 pt), caption di  |
|                  bawah tengah, lebar maksimal 13.5 cm (pas di margin Word 4-4-3-3 cm).  |
+-----------------------------------------------------------------------------------------+
```

---

## 2. GALERI ACUAN STANDAR VISUAL RESMI (OFFICIAL BENCHMARK GALLERY)

Setiap diagram yang dirancang oleh AI Agent **WAJIB MENYESUAIKAN DIRI** dengan 4 contoh standar visual resmi yang tersimpan di direktori `ASSETS/DIAGRAM/STANDARD_EXAMPLES/`:

```text
ASSETS/DIAGRAM/STANDARD_EXAMPLES/
├── 01_contoh_use_case_diagram.png       <- Standar Visual UML: Use Case Diagram & System Boundary
├── 02_simbol_erd_chen_notation.png      <- Standar Simbol ERD Notasi Peter Chen Akademik
├── 03_contoh_erd_akademik.png           <- Standar Contoh ERD Akademik Lengkap & Kardinalitas
└── 04_contoh_dfd_level_0_konteks.png    <- Standar Visual DFD: Diagram Konteks / Level 0
```

### 2.1 Ringkasan Bedah Visual Contoh Resmi
1. **Use Case Diagram (`01_contoh_use_case_diagram.png`)**:
   - Kotak pembatas sistem (*System Boundary*) persegi panjang dengan judul `«subsystem» [Nama Sistem]` di sudut kiri atas.
   - Aktor berbentuk *stick-figure* manusia monokrom di luar kotak boundary (kiri & kanan).
   - Use case berbentuk elips horizontal tersusun vertikal di dalam kotak boundary.
   - Garis asosiasi solid lurus tanpa panah; relasi `<<include>>`/`<<extend>>` berupa garis putus-putus berpanah terbuka.
2. **ERD Notasi Peter Chen (`02_simbol_erd_chen_notation.png` & `03_contoh_erd_akademik.png`)**:
   - **Entitas Kuat**: Persegi panjang garis tunggal; **Entitas Lemah**: Persegi panjang garis ganda.
   - **Relasi**: Belah ketupat (*diamond*) garis tunggal; **Relasi Identifikasi**: Belah ketupat garis ganda.
   - **Atribut**: Elips garis tunggal; **Primary Key**: Elips dengan teks bergaris bawah (*underline*); **Multivalue**: Elips ganda; **Derivatif**: Elips putus-putus.
   - **Kardinalitas**: Label eksplisit `1`, `N`, atau `M` pada garis penghubung entitas dan relasi.
3. **DFD Level 0 / Diagram Konteks (`04_contoh_dfd_level_0_konteks.png`)**:
   - Lingkaran proses tunggal di tengah bertuliskan nama sistem secara lengkap.
   - Entitas eksternal berupa persegi panjang berlabel HURUF KAPITAL TEBAL.
   - Panah aliran data terarah berlabel dokumen/informasi spesifik (dilarang panah tanpa label).

---

## 3. EKOSISTEM ENGINE AUTO-SVG (`AI_program/diagram_engine/`)

Seluruh diagram diprogram berbasis kode dan dirender otomatis ke **`.svg`** melalui Node.js engine `AI_program/diagram_engine/render.mjs` atau CLI Python `AI_program/scripts/render_diagram.py`:

| Engine | Ekstensi Sumber | Teknologi Layout | Keunggulan & Kegunaan Utama |
|---|---|---|---|
| **React Flow + ELK.js / Dagre** | `.flow.json` / `.diagram.json` | `elkjs` (ortogonal/hierarkis) & `@dagrejs/dagre` + `@xyflow/react` | Use Case Diagram (`«subsystem»` + stick-figure), Flowchart ANSI/ISO, DFD Level 1, Arsitektur Sistem, plus ekspor preview interaktif HTML React Flow. |
| **Graphviz** | `.dot` / `.gv` | `@viz-js/viz` (WASM offline) atau native `dot` CLI | ERD Notasi Peter Chen (entitas kotak, relasi diamond, PK underline), DFD Konteks Level 0, graf ketergantungan kompleks. |
| **D2** | `.d2` | `d2` CLI (`--layout=elk` / `--layout=dagre`) | Arsitektur sistem modern, DFD, dan diagram blok berbasis teks deklaratif (jika CLI `d2` terpasang pada sistem). |

### 3.1 Perintah Otomatis Render ke SVG
```powershell
# Render satu berkas sumber (.flow.json, .dot, .gv, atau .d2) ke .svg otomatis
python AI_program/scripts/render_diagram.py ASSETS/DIAGRAM/use_case_sistem.flow.json

# Render dengan pilihan layout spesifik (elk atau dagre) + HTML preview React Flow
python AI_program/scripts/render_diagram.py ASSETS/DIAGRAM/flowchart_wp.flow.json --layout=dagre --reactflow-html=AI_program/temp/preview_flowchart.html

# Render Graphviz (.dot) -> .svg otomatis (offline via @viz-js/viz WASM atau native dot)
python AI_program/scripts/render_diagram.py ASSETS/DIAGRAM/erd_sistem.dot

# Batch render SEMUA diagram di ASSETS/DIAGRAM/ menjadi .svg terbaru
python AI_program/scripts/render_diagram.py --all
```

### 3.2 Integrasi Otomatis SVG ke Word (`build_skripsi.py`), Grafik Ilmiah (`render_charts.py`), & Draw.io MCP
1. Pada berkas draf Markdown (`drafts/*.md`), referensikan langsung file `.svg`:
   ```markdown
   ![Gambar 3.1 Diagram Konteks Sistem](ASSETS/DIAGRAM/diagram_konteks.svg)
   ```
2. Saat `AI_program/scripts/build_skripsi.py` berjalan, setiap gambar `.svg` akan otomatis dikonversi secara lokal (100% offline) via PyMuPDF (`fitz`) menjadi PNG resolusi tinggi (300 DPI) di `AI_program/temp/svg_cache/` dan disisipkan ke dokumen Word dengan *Smart Image Sizing*.
3. API Python `AI_program/scripts/render_academic_diagrams.py` mendukung: `render_use_case_diagram`, `render_chen_erd`, `render_dfd_context`, `render_dfd_level_1`, `render_activity_swimlane`, `render_flowchart`, dan `render_system_architecture`.
4. Untuk grafik hasil evaluasi dan perangkingan pada BAB IV/V, gunakan `AI_program/scripts/render_charts.py` (300 DPI grayscale berarsir) khusus dari data empiris riil mahasiswa. Untuk peninjauan diagram interaktif di editor Draw.io, gunakan MCP `drawio` (`@drawio/mcp`).

---

## 4. TEMPLATE SINTAKS BAKU PER JENIS DIAGRAM

### 4.1 Use Case Diagram — React Flow + ELK.js (`.flow.json` -> `.svg`)
```json
{
  "title": "Use Case Diagram Sistem Pendukung Keputusan",
  "diagramType": "usecase",
  "layout": "elk",
  "direction": "LR",
  "groups": [
    {
      "id": "sys",
      "label": "«subsystem»\nSistem Pendukung Keputusan",
      "direction": "TB"
    }
  ],
  "nodes": [
    { "id": "admin", "label": "Administrator", "shape": "actor" },
    { "id": "pimpinan", "label": "Pimpinan", "shape": "actor" },
    { "id": "uc1", "label": "Login Sistem", "shape": "usecase", "group": "sys" },
    { "id": "uc2", "label": "Kelola Kriteria & Bobot", "shape": "usecase", "group": "sys" },
    { "id": "uc3", "label": "Proses Hitung Algoritma", "shape": "usecase", "group": "sys" },
    { "id": "uc4", "label": "Cetak Laporan Rekomendasi", "shape": "usecase", "group": "sys" }
  ],
  "edges": [
    { "source": "admin", "target": "uc1", "arrow": "none" },
    { "source": "admin", "target": "uc2", "arrow": "none" },
    { "source": "admin", "target": "uc3", "arrow": "none" },
    { "source": "uc1", "target": "pimpinan", "arrow": "none" },
    { "source": "uc4", "target": "pimpinan", "arrow": "none" }
  ]
}
```

### 4.2 ERD Notasi Peter Chen — Graphviz (`.dot` -> `.svg`)
```dot
graph ChenERD {
  graph [bgcolor="#FFFFFF", fontname="Times New Roman", pad="0.3", ranksep="0.55", nodesep="0.4", splines=true];
  node [fontname="Times New Roman", fontsize=11, color="#000000", fillcolor="#FFFFFF", style="filled", penwidth=1.4];
  edge [fontname="Times New Roman", fontsize=10, color="#000000", penwidth=1.2];

  // Entitas (Kotak)
  E_mahasiswa [label="mahasiswa", shape=box, penwidth=1.6];
  E_dosen     [label="dosen", shape=box, penwidth=1.6];

  // Atribut (Elips, PK bergaris bawah)
  A_nim  [label=<<u><b>nim</b></u>>, shape=ellipse];
  A_nama [label="nama_mhs", shape=ellipse];
  A_nip  [label=<<u><b>nip</b></u>>, shape=ellipse];

  E_mahasiswa -- A_nim;
  E_mahasiswa -- A_nama;
  E_dosen -- A_nip;

  // Relasi (Belah Ketupat) & Kardinalitas
  R_bimbing [label="membimbing", shape=diamond, penwidth=1.5];
  E_dosen -- R_bimbing [label=" 1 "];
  R_bimbing -- E_mahasiswa [label=" N "];
}
```

### 4.3 DFD Level 0 / Diagram Konteks — Graphviz (`.dot` -> `.svg`) atau D2 (`.d2` -> `.svg`)

**Contoh Graphviz (`.dot`):**
```dot
digraph DFDKonteks {
  graph [rankdir=LR, bgcolor="#FFFFFF", fontname="Times New Roman", pad="0.3", ranksep="1.2", nodesep="0.6"];
  node [fontname="Times New Roman", fontsize=11, color="#000000", fillcolor="#FFFFFF", style="filled"];
  edge [fontname="Times New Roman", fontsize=10, color="#000000", penwidth=1.2, arrowsize=0.8];

  PROSES [label="Sistem Informasi\nPendukung Keputusan", shape=circle, penwidth=2.0, width=1.8];
  ADMIN  [label="ADMIN", shape=box, penwidth=1.6];
  PIMPINAN [label="PIMPINAN", shape=box, penwidth=1.6];

  ADMIN -> PROSES [label=" Data Kriteria & Alternatif "];
  PROSES -> ADMIN [label=" Informasi Hasil Perhitungan "];
  PROSES -> PIMPINAN [label=" Laporan Rekomendasi "];
  PIMPINAN -> PROSES [label=" Verifikasi Keputusan "];
}
```

**Contoh D2 (`.d2` — menggunakan layout ELK/Dagre):**
```d2
direction: right

ADMIN: "ADMIN" {
  shape: rectangle
  style: { fill: "#ffffff"; stroke: "#000000"; font-color: "#000000" }
}
PROSES: "Sistem Informasi\nPendukung Keputusan" {
  shape: circle
  style: { fill: "#ffffff"; stroke: "#000000"; font-color: "#000000"; stroke-width: 2 }
}
PIMPINAN: "PIMPINAN" {
  shape: rectangle
  style: { fill: "#ffffff"; stroke: "#000000"; font-color: "#000000" }
}

ADMIN -> PROSES: "Data Kriteria & Alternatif"
PROSES -> ADMIN: "Informasi Hasil Perhitungan"
PROSES -> PIMPINAN: "Laporan Rekomendasi"
PIMPINAN -> PROSES: "Verifikasi Keputusan"
```

### 4.4 Flowchart Algoritma ANSI/ISO — React Flow + Dagre/ELK.js (`.flow.json` -> `.svg`)
Shape standar ANSI/ISO yang didukung: `terminator` (Mulai/Selesai), `io` (Jajar Genjang Input/Output), `process` (Persegi Panjang Proses), `decision` (Belah Ketupat Keputusan), `database` (Silinder Basis Data), `datastore` (Garis Ganda Terbuka DFD).

```json
{
  "title": "Flowchart Metode Komputasi",
  "diagramType": "flowchart",
  "layout": "dagre",
  "direction": "TB",
  "nodes": [
    { "id": "n1", "label": "Mulai", "shape": "terminator" },
    { "id": "n2", "label": "Input Data Kriteria & Bobot", "shape": "io" },
    { "id": "n3", "label": "Normalisasi Bobot", "shape": "process" },
    { "id": "n4", "label": "Data Valid?", "shape": "decision" },
    { "id": "n5", "label": "Tampilkan Laporan Peringkat", "shape": "io" },
    { "id": "n6", "label": "Selesai", "shape": "terminator" }
  ],
  "edges": [
    { "source": "n1", "target": "n2" },
    { "source": "n2", "target": "n4" },
    { "source": "n4", "target": "n2", "label": "Tidak" },
    { "source": "n4", "target": "n3", "label": "Ya" },
    { "source": "n3", "target": "n5" },
    { "source": "n5", "target": "n6" }
  ]
}
```

---

## 5. ATURAN PROPORSI CETAK & QUALITY CONTROL

1. **Proporsi Dimensi Gambar pada Kertas A4 (Smart Image Sizing)**:
   - **Diagram Landscape (lebar ≥ tinggi)**: Lebar maksimal **13.5 cm**, tinggi maksimal **11.0 cm**.
   - **Diagram Portrait (tinggi > lebar)**: Tinggi maksimal **12.0 cm** agar tidak meluber ke halaman berikutnya.
   - **Anti-Orphan Caption**: Setiap gambar memiliki atribut `keep_with_next = True` di Word.
   - **Format Caption Baku**: Di **bawah tengah** gambar dengan format **Gambar X.X** (Bold) diikuti spasi ganda dan Judul Gambar (Reguler), spasi 1.0.
2. **Checklist QC Diagram Sebelum Masuk Naskah**:
   - [ ] Format output utama adalah vektor **`.svg`** yang dirender otomatis dari `.flow.json`, `.dot`, atau `.d2`.
   - [ ] Bentuk visual sesuai galeri acuan di `ASSETS/DIAGRAM/STANDARD_EXAMPLES/`.
   - [ ] Latar belakang putih murni (`#FFFFFF`), garis dan teks hitam (`#000000`), tanpa warna dekoratif atau bayangan.
   - [ ] Tidak ada label teks yang terpotong atau garis saling menabrak secara tidak terbaca.
   - [ ] Seluruh nama aktor, entitas, atribut, dan proses sinkron dengan `CONTEXT_SKRIPSI.txt`.
   - [ ] Dilengkapi narasi paragraf akademik pengantar dan penjelas di naskah skripsi (spasi 1.5).
