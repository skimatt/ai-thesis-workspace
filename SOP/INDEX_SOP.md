# INDEKS DAN PEMETAAN SOP WORKSPACE SKRIPSI

Dokumen ini menjadi direktori induk pemetaan SOP operasional di dalam workspace `PEDOMAN_SKIPSI_AGENTS/SOP/`. Panduan teknis per-mode kerja Antigravity juga tersedia pada `.agents/skills/*/SKILL.md`.

Setiap AI Agent yang mencari aturan tertentu dapat langsung merujuk pada file terkait di bawah ini:

| Nama Konsep SOP | File Implementasi di `SOP/` | Deskripsi & Ruang Lingkup |
|---|---|---|
| **SOP_PENULISAN** | [AI_AGENTS_SOP_PEDOMAN_SKRIPSI_ALMUSLIM.md](AI_AGENTS_SOP_PEDOMAN_SKRIPSI_ALMUSLIM.md) | Struktur naskah skripsi dari BAB I hingga BAB V, cara penyusunan paragraf, alur logika, dan kaidah kebahasaan akademik. |
| **SOP_FORMAT** | [AI_AGENTS_SOP_PEDOMAN_SKRIPSI_ALMUSLIM.md](AI_AGENTS_SOP_PEDOMAN_SKRIPSI_ALMUSLIM.md) | Aturan margin (4-4-3-3), jenis font (Times New Roman), spasi 1.5 (naskah utama) / 1.0 (abstrak, tabel, gambar, daftar pustaka), penomoran halaman (romawi & arab), format tabel, gambar, rumus matematika, dan Word heading styles. |
| **SOP_AI_INTEGRITY** | [AI_AGENTS_WRITING_INTEGRITY_HUMAN_AUTHORED_SOP.md](AI_AGENTS_WRITING_INTEGRITY_HUMAN_AUTHORED_SOP.md) | Integritas akademik mahasiswa, pencegahan fabrikasi data/sitasi, kepatuhan Permendikbudristek No. 39/2021, batasan bantuan AI, dan prinsip human-authored. |
| **SOP_DIAGRAM** | [SOP_DIAGRAM.md](SOP_DIAGRAM.md) | Standar perancangan ERD, UML, DFD, Flowchart, & Arsitektur berbasis Auto-SVG Engine (React Flow + Dagre/ELK.js, Graphviz `.dot`, D2 `.d2`) monokrom bersih & presisi. |
| **SOP_REFERENSI** | [SOP_REFERENSI.md](SOP_REFERENSI.md) | Tata cara pencatatan literatur ke `REFERENSI/index.md`, pemberian ID `REF-xxx`, verifikasi DOI/URL, dan siklus status `DISCOVERED` hingga `USED`. |

---

## Urutan Pembacaan SOP Berdasarkan Mode Kerja:
1. **Mode AUDIT & PENYELARASAN**: Baca `AGENTS.md` -> `CONTEXT_SKRIPSI.txt` -> `SOP/INDEX_SOP.md`.
2. **Mode RESEARCH & LITERATUR**: Baca `SOP_REFERENSI.md` -> `SOP_AI_INTEGRITY.md`.
3. **Mode WRITING & DOKUMEN**: Baca `AI_AGENTS_SOP_PEDOMAN_SKRIPSI_ALMUSLIM.md` -> `SOP_AI_INTEGRITY.md`.
4. **Mode DIAGRAM & ARSITEKTUR**: Baca `SOP_DIAGRAM.md`.
5. **Mode QUALITY ASSURANCE (QA)**: Periksa kepatuhan terhadap seluruh SOP di atas.
