# OUTPUT - DIREKTORI PRODUK FINAL SKRIPSI

Direktori ini **HANYA** diperuntukkan bagi naskah final yang telah lolos 100% Quality Gate v3.0 melalui `python AI_program/scripts/release_final.py`.

## Aturan Berkas di Direktori Ini:
1. **Hard Gate Terkunci**: Ekspor ke `OUTPUT/` hanya diizinkan melalui `release_final.py` setelah `qa_audit.py` berstatus `PASSED`.
2. **Kriteria Kelolosan Quality Gate**:
   - 0 placeholder (`[NEEDS USER INPUT]`, `[DATA REQUIRED]`, template `[...]`).
   - 100% sitasi Harvard terverifikasi di `REFERENSI/reference_registry.yaml` (`VERIFIED`/`USED`), 0 sitasi gaya IEEE `[1]`, dan 0 *orphan bibliography*.
   - Bebas data/statistik fiktif dan bebas simbol bullet (`*`, `-`, `•`).
   - Format margin A4 `4-4-3-3 cm`, *Times New Roman*, penomoran halaman Romawi/Arab, serta tebal minimal `80 halaman`.
   - Tidak ada komentar Word atau *Track Changes* menggantung pada `workspace/skripsi_aktif.docx`.
3. **Penamaan Baku**:
   - `SKRIPSI_FINAL_[NAMA]_[TAHUN].docx`
   - `SKRIPSI_FINAL_[NAMA]_[TAHUN].pdf`
