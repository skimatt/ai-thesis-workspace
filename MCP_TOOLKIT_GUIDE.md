# PANDUAN INTEGRASI MCP & LOCAL TOOLKIT (v2.0)
## WORKSPACE SKRIPSI INFORMATIKA — UNIVERSITAS ALMUSLIM (ANTIGRAVITY HYBRID ENGINE)

**Document ID:** GUIDE-MCP-002 | **Version:** 2.0 | **Status:** OFFICIAL WORKSPACE COMPANION

---

## 1. ARSITEKTUR HYBRID LIVE-WORD & MCP
Workspace ini mengintegrasikan **4 Pilar MCP / Plugin Antigravity Desktop** dengan **Engine Python + Node.js Lokal**:

1. **Word Live MCP (`word-mcp-live`)**: Penyuntingan *live* dokumen Microsoft Word (`workspace/skripsi_aktif.docx`) langsung saat terbuka di Windows dengan *Native Track Changes*, *Comments*, dan *Per-Action Undo (`Ctrl+Z`)*.
2. **Draw.io MCP (`@drawio/mcp`)**: Pratinjau dan penyuntingan diagram interaktif `.drawio` melalui editor Draw.io.
3. **Mendeley MCP (`mendeley-mcp`) & `scientific-literature`**: Penelusuran pustaka lokal, sinkronisasi PDF, dan perbaikan metadata DOI.
4. **Local Python + Node.js Toolkit (`AI_program/scripts/`)**: Automasi *offline* yang deterministik untuk sinkronisasi konteks, *Word Diff/Pull*, Auto-SVG monokrom, grafik 300 DPI, tabel 3 garis, Quality Gate v3.0, dan Hard Release Gate.

---

## 2. KONFIGURASI MCP AKTIF (`C:\Users\HP643\.gemini\config\mcp_config.json`)

Server MCP lokal berikut sudah terpasang dan dikonfigurasi secara non-destruktif berdampingan dengan `blender` dan `mendeley`:

```json
{
  "mcpServers": {
    "word": {
      "command": "C:\\Users\\HP643\\.local\\bin\\word-mcp-live.exe",
      "args": [],
      "env": {
        "MCP_AUTHOR": "Antigravity Thesis Assistant",
        "MCP_AUTHOR_INITIALS": "AI"
      }
    },
    "drawio": {
      "command": "C:\\Program Files\\nodejs\\node.exe",
      "args": [
        "d:\\Perkuliahan\\PEDOMAN_SKIPSI_AGENTS\\AI_program\\diagram_engine\\node_modules\\@drawio\\mcp\\src\\index.js"
      ]
    }
  }
}
```

> [!NOTE]
> Di Windows PowerShell 5.1 dengan *ExecutionPolicy* ketat, memanggil entrypoint `node.exe` lokal dan binary `uv tool` (`word-mcp-live.exe`) menghindari pemblokiran `.ps1` dan mempercepat *startup* MCP.

---

## 3. DAFTAR TOOLKIT LOKAL (`AI_program/scripts/`)

| Skrip | Fungsi Utama | Perintah Eksekusi |
|---|---|---|
| [sync_context.py](AI_program/scripts/sync_context.py) | Sinkronisasi 2-arah `CONTEXT_SKRIPSI.txt` <-> `config/thesis.yaml` | `python AI_program/scripts/sync_context.py --sync` |
| [sync_references.py](AI_program/scripts/sync_references.py) | *Single Source of Truth* `reference_registry.yaml` -> `index.md`, `.bib`, `07_DAFTAR_PUSTAKA.md` | `python AI_program/scripts/sync_references.py sync` |
| [docx_sync.py](AI_program/scripts/docx_sync.py) | Deteksi editan manual, *Comments*, *Track Changes*, snapshot, & *reverse pull* Word -> MD | `python AI_program/scripts/docx_sync.py diff` |
| [build_skripsi.py](AI_program/scripts/build_skripsi.py) | Kompilator 2-Pass A4 (4-4-3-3), OMML, dengan proteksi anti-timpa `skripsi_aktif.docx` | `python AI_program/scripts/build_skripsi.py --bootstrap` |
| [render_diagram.py](AI_program/scripts/render_diagram.py) | Renderer Auto-SVG Monokrom (React Flow + ELK.js/Dagre, Graphviz WASM, D2) -> `.svg` | `python AI_program/scripts/render_diagram.py --all` |
| [render_academic_diagrams.py](AI_program/scripts/render_academic_diagrams.py) | API Python Use Case, Chen ERD, DFD Level 0 & 1, Activity Swimlane, Flowchart, Arsitektur | `python AI_program/scripts/render_academic_diagrams.py` |
| [render_charts.py](AI_program/scripts/render_charts.py) | Grafik batang peringkat, *Confusion Matrix*, & metrik evaluasi 300 DPI berarsir monokrom | Import di skrip analisis BAB IV/V |
| [table_styler.py](AI_program/scripts/table_styler.py) | Pembuat & penata ulang *in-place* Tabel 3 Garis Terbuka maks 14.0 cm | `restyle_all_tables_in_docx(...)` |
| [qa_audit.py](AI_program/scripts/qa_audit.py) | Quality Gate v3.0 (placeholder, Harvard/IEEE/orphan, Word sync, & `progress.json`) | `python AI_program/scripts/qa_audit.py` |
| [release_final.py](AI_program/scripts/release_final.py) | Hard Gate ekspor naskah lolos QA ke `OUTPUT/SKRIPSI_FINAL_[NAMA]_[TAHUN].docx` | `python AI_program/scripts/release_final.py` |

---

## 4. ALUR KERJA HARIAN NON-DESTRUKTIF

```text
[1] LENGKAPI PARAMETER & PUSTAKA
    Isi CONTEXT_SKRIPSI.txt -> sync_context.py --sync
    Verifikasi jurnal via Mendeley MCP / OpenAlex -> sync_references.py sync
       ↓
[2] BOOTSTRAP SEKALI SAJA (AWAL)
    Tulis kerangka draf di drafts/ -> build_skripsi.py --bootstrap
    Menghasilkan workspace/skripsi_aktif.docx + snapshot baseline pertama.
       ↓
[3] KOLABORASI LIVE DI WORD (TANPA MENIMPA EDITAN MANUAL)
    Cek perubahan/komentar dosen -> docx_sync.py diff
    Tarik perubahan manual ke MD -> docx_sync.py pull
    Sunting bagian tertentu via Word Live MCP (word_live_*, Track Changes ON)
    Simpan baseline baru -> docx_sync.py snapshot
       ↓
[4] QA v3.0 & HARD RELEASE GATE
    Jalankan qa_audit.py hingga PASSED -> release_final.py ke OUTPUT/
```
