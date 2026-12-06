---
name: skripsi-diagram-tabel
description: >-
  Use this skill in DIAGRAM mode or when creating technical system diagrams
  (Use Case, Chen ERD, DFD Level 0/1, Activity Swimlane, Flowchart, System
  Architecture), monochrome evaluation charts, Draw.io diagrams, or 3-line open
  academic tables for the thesis.
---

# Pembuatan Diagram Monokrom, Grafik Ilmiah, & Tabel Akademik

Gunakan prosedur ini pada Mode `DIAGRAM` dan pembuatan aset visual naskah sesuai `SOP/SOP_DIAGRAM.md` dan `ASSETS/DIAGRAM/STANDARD_EXAMPLES/`.

## Pemilihan Engine yang Tepat
1. **Diagram Teknis Standar Almuslim (`AI_program/scripts/render_academic_diagrams.py`) -> Vektor `.svg`**:
   - `render_use_case_diagram`: Use Case Diagram (`«subsystem»` boundary, stick-figure aktor, ELK.js).
   - `render_chen_erd`: ERD Notasi Peter Chen (entitas kotak, relasi diamond, PK underline, kardinalitas, Graphviz).
   - `render_dfd_context`: DFD Level 0 / Diagram Konteks.
   - `render_dfd_level_1`: DFD Level 1 dengan proses bernomor (`1.0`, `2.0`), entitas luar, dan *Data Store* terbuka (`D1`).
   - `render_activity_swimlane`: Activity Diagram 2 Swimlane (Aktor vs Sistem).
   - `render_flowchart`: Flowchart Algoritma ANSI/ISO (ELK.js / Dagre).
   - `render_system_architecture`: Arsitektur Sistem Berlapis (*tiers*).
   - Render ulang seluruh berkas sumber `.flow.json`/`.dot`/`.d2` di `ASSETS/DIAGRAM/`:
     ```powershell
     python AI_program/scripts/render_diagram.py --all
     ```
2. **Diagram Interaktif Editabel (`drawio` MCP / `@drawio/mcp`)**:
   - Gunakan server MCP `drawio` ketika mahasiswa ingin meninjau atau memodifikasi diagram secara visual di editor Draw.io sebelum diekspor.
3. **Grafik Hasil Pengujian & Perangkingan (`AI_program/scripts/render_charts.py`) -> PNG 300 DPI + SVG**:
   - Gunakan `render_ranking_bar_chart`, `render_confusion_matrix_plot`, atau `render_metrics_comparison_chart` dengan skema grayscale berarsir (*hatching*) hanya menggunakan angka hasil pengujian riil dari mahasiswa.
4. **Tabel Tiga Garis Terbuka (`AI_program/scripts/table_styler.py`)**:
   - Lebar total maksimum `14.0 cm`, tanpa garis vertikal, header berulang (`tblHeader`), anti-terbelah (`cantSplit`), dan caption di atas tabel tanpa tanda titik di akhir judul.
