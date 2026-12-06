# Security & Privacy Policy

## 1. Perlindungan Data Penelitian & Privasi
Workspace ini dirancang untuk mendampingi penyusunan skripsi berbasis data empiris nyata. Saat menggunakan repositori ini secara lokal maupun mempublikasikan fork Anda:
- **Jangan pernah melakukan commit** terhadap berkas `.env`, kredensial API, atau token akses pribadi.
- **Anonimkan data sensitif responden/instansi** (NIK, nomor telepon, alamat pribadi, maupun data rahasia perusahaan) sebelum mendorong berkas draf atau lampiran ke repositori Git publik.
- Berkas kunci sementara Microsoft Word (`~$*.docx`), cache internal (`AI_program/temp/`), dan `.snapshots/` secara default sudah dikecualikan di `.gitignore`.

## 2. Keamanan Eksekusi Lokal & MCP
- Server MCP `word-mcp-live` dan `@drawio/mcp` berjalan secara lokal melalui transport `stdio` tanpa mengirim isi naskah Anda ke server pihak ketiga di luar AI client yang Anda gunakan.
- Sebelum menjalankan `build_skripsi.py --force-rebuild`, pastikan salinan cadangan dokumen Word aktif telah tersimpan melalui `docx_sync.py snapshot`.

## 3. Melaporkan Celah Keamanan
Jika Anda menemukan kerentanan keamanan pada skrip otomasi atau konfigurasi template, harap laporkan secara bertanggung jawab melalui [GitHub Issues](https://github.com/skimatt/ai-thesis-workspace/issues) dengan menandai `[SECURITY]` tanpa mengekspos data sensitif apa pun.
