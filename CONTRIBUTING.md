# Panduan Kontribusi (Contributing Guidelines)

Terima kasih telah tertarik mengembangkan **AI Thesis Workspace**! Kontribusi Anda membantu mahasiswa Informatika menyusun karya ilmiah secara rapi, terstruktur, dan bebas fabrikasi data.

## 1. Persiapan Lingkungan Lokal

1. **Fork & Clone** repositori ini:
   ```bash
   git clone https://github.com/skimatt/ai-thesis-workspace.git
   cd ai-thesis-workspace
   ```
2. **Pasang Dependensi Python (3.11+)**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Pasang Dependensi Engine Diagram Node.js (18+)**:
   ```bash
   npm --prefix AI_program/diagram_engine ci
   ```
4. **Jalankan Inisialisasi & Validasi Awal**:
   ```bash
   python new_project.py
   ```

## 2. Aturan Wajib Kontributor

Setiap *Pull Request* wajib mematuhi standar berikut:
1. **Patuhi 4 Pilar Anti-Halusinasi**: Jangan pernah menambahkan data contoh fiktif yang disamarkan sebagai data riil atau referensi berstatus `VERIFIED` tanpa berkas/bukti verifikasi.
2. **Kompatibilitas Lintas Platform untuk Core Tests**: Skrip di `AI_program/scripts/` yang diuji pada CI Linux (`ubuntu-latest`) tidak boleh gagal impor jika `win32com.client` (khusus Windows MS Word) tidak tersedia.
3. **Batas Ukuran `AGENTS.md`**: Pertahankan ukuran `AGENTS.md` tetap **< 23.000 bytes** agar tidak terpotong oleh batas konteks aturan Antigravity (pindahkan prosedur panjang ke `.agents/skills/*/SKILL.md`).
4. **Lulus Seluruh Pengujian**:
   ```bash
   python -m unittest discover -s AI_program/tests -p "test_*.py" -v
   python AI_program/scripts/sync_context.py --status
   python AI_program/scripts/sync_references.py check
   ```

## 3. Jenis Kontribusi yang Sangat Diharapkan
- **Preset Template Kampus Baru**: Menambahkan konfigurasi `config/chapters.yaml` dan `config/document.yaml` untuk pedoman fakultas/universitas lain (mis. standar 5 BAB APTIKOM atau format IEEE/APA).
- **Perluasan Generator Diagram**: Menambahkan dukungan tipe diagram baru pada `AI_program/scripts/render_academic_diagrams.py` (mis. *Sequence Diagram*, *Class Diagram*) dengan gaya monokrom bersih.
- **Peningkatan QA Gate & Pengujian**: Menambahkan *test case* baru di `AI_program/tests/test_workspace.py`.
