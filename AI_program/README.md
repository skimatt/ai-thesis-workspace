# AI_program - AREA KERJA INTERNAL AGENT

Folder ini berisi mesin otomasi internal dan berkas kerja sementara bagi AI Agent.

## Subfolder:
- `diagram_engine/` : Engine Auto-SVG berbasis Node.js (`ELK.js`, `Dagre`, `@viz-js/viz`, & `@drawio/mcp`).
- `scripts/`        : Skrip otomasi inti (`sync_context.py`, `sync_references.py`, `docx_sync.py`, `build_skripsi.py`, `render_academic_diagrams.py`, `render_charts.py`, `table_styler.py`, `qa_audit.py`, `release_final.py`).
- `tests/`          : Unit & integration test suite (`unittest`).
- `working/`        : Master template Word (`template_skripsi_almuslim.docx`) dan `.snapshots/`.
- `logs/`           : State pelacakan progres (`progress.json`).
- `temp/`           : Berkas cache SVG, *shadow reader* `.docx`, dan konversi sementara.

## ATURAN KETAT:
1. Berkas di dalam folder ini **BUKAN** data penelitian resmi.
2. File di dalam folder ini **TIDAK BOLEH** dipindahkan langsung ke `OUTPUT/` tanpa melalui Quality Gate (`release_final.py`).
3. Agen dilarang memperlakukan teks atau angka yang dihasilkan di folder ini sebagai bukti ilmiah yang terverifikasi (*anti circular reasoning*).
