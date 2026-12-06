# Changelog

Seluruh perubahan penting pada **AI Thesis Workspace** didokumentasikan pada berkas ini mengikuti konvensi [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [4.0.0] — 2026-12-06
### Added
- **Non-Destructive Word Diff & Reverse Sync (`AI_program/scripts/docx_sync.py`)**: Safe open-file reader, ekstraksi komentar Word (`word/comments.xml`), inspektor *Track Changes* (`<w:ins>` / `<w:del>`), snapshot structural diff, dan *reverse sync* `.docx` → `drafts/*.md`.
- **Integrasi MCP Antigravity Desktop**: Dukungan penuh `word-mcp-live` (Live Word COM, *Native Track Changes*, *Comments*, `Ctrl+Z` Undo), `@drawio/mcp` (Draw.io interaktif), serta `mendeley-mcp` / `scientific-literature`.
- **5 Antigravity Workspace Skills (`.agents/skills/`)**: *Progressive disclosure* untuk mode Word Live, Riset Pustaka, Diagram & Tabel, Penulisan 6 BAB, dan QA/Finalisasi.
- **Single Source of Truth (`sync_context.py` & `sync_references.py`)**: Sinkronisasi dua arah `CONTEXT_SKRIPSI.txt` ↔ `config/thesis.yaml` serta generator otomatis `REFERENSI/index.md`, `bibliography.bib`, dan `drafts/07_DAFTAR_PUSTAKA.md`.
- **Perluasan Engine Visual (`render_academic_diagrams.py` & `render_charts.py`)**: DFD Level 1, Activity Diagram 2 Swimlane, Arsitektur Sistem Berlapis, serta grafik evaluasi 300 DPI monokrom berarsir (`matplotlib`).
- **Quality Gate v3.0 & Hard Release Gate (`qa_audit.py` & `release_final.py`)**: Deteksi placeholder `[...]` komprehensif, sitasi Harvard naratif + kurung, larangan IEEE `[1]`, *orphan bibliography* 2 arah, pembaruan otomatis `progress.json`, dan pemblokiran ekspor ke `OUTPUT/` bila belum `PASSED`.
- **Standar Open-Source & CI**: `LICENSE` (MIT), `CITATION.cff`, `pyproject.toml`, `requirements.txt`, `.github/workflows/ci.yml`, dan template Issue/PR.

### Changed
- **Proteksi Anti-Timpa (`build_skripsi.py`)**: Menambahkan mode `--bootstrap` dan penolakan otomatis jika `workspace/skripsi_aktif.docx` memiliki editan manual/komentar yang belum di-`pull`, serta guard lintas-platform untuk `win32com`.
- **Optimasi `AGENTS.md` v4.0**: Diringkas di bawah 24 KB (~15 KB) agar termuat penuh tanpa pemotongan konteks pada Antigravity Desktop.
- **Perbaikan `new_project.py` & `table_styler.py`**: Memperbaiki bug `KeyError` pada setup interaktif, menyamakan lebar tabel 8 kolom tepat `14.0 cm`, menghapus titik akhir caption tabel, dan menambahkan `restyle_all_tables_in_docx()`.

## [3.0.0] — 2026-11-02
### Added
- Arsitektur modular 6 BAB berbasis YAML (`config/thesis.yaml`, `config/document.yaml`, `config/chapters.yaml`) dengan opsi toggle ke 5 BAB APTIKOM.
- Compiler Word 2-Pass (`build_skripsi.py`), konversi rumus LaTeX → native Office Math (OMML), dan Auto-SVG Vector Engine (`AI_program/diagram_engine/render.mjs` berbasis ELK.js, Dagre, & Graphviz WASM).
- Pre-Flight QA Audit (`qa_audit.py`) dan unit test suite (`AI_program/tests/test_workspace.py`).

## [1.0.0] — 2026-10-20
### Added
- Tata kelola awal `AGENTS.md`, 4 Pilar Anti-Halusinasi, `CONTEXT_SKRIPSI.txt`, dan seri SOP resmi FIKOM Universitas Almuslim.
