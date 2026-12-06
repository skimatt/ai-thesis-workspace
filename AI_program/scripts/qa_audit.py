"""
QA AUDIT MODULE - PRE-FLIGHT QUALITY GATE INSPECTOR (v3.0)
Universitas Almuslim - Fakultas Ilmu Komputer - Program Studi Informatika
SOP: AGENTS.md (10 Aspek Quality Control)

Memeriksa secara menyeluruh:
1. Placeholder sisa ([NEEDS USER INPUT], [DATA REQUIRED], dan seluruh template [...] di drafts/, CONTEXT_SKRIPSI.txt, thesis.yaml)
2. Integritas Sitasi Harvard (Kurung & Naratif) vs reference_registry.yaml (VERIFIED/USED) & 07_DAFTAR_PUSTAKA.md
   + Larangan Sitasi IEEE ([1], [2, 3]) + Deteksi Orphan Bibliography 2 arah
3. Keberadaan fisik berkas gambar/diagram (.svg/.png/.jpg)
4. Estimasi jumlah kata dan ketebalan halaman (Syarat minimal 80 halaman)
5. Kepatuhan Aturan Anti-Bullet (100% Alfanumerik Bertingkat)
6. Integritas Pustaka Fisik PDF & Format BibTeX / Registry
7. Validasi Konfigurasi Proyek YAML (config/thesis.yaml, chapters.yaml, document.yaml)
8. Status Sinkronisasi Word Aktif (komentar belum selesai, Track Changes, editan belum di-pull)
9. Pembaruan otomatis AI_program/logs/progress.json
"""

import datetime
import glob
import json
import os
import re
import sys
from pathlib import Path
import yaml

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


EXPLICIT_PLACEHOLDER_PATTERNS = [
    r"\[NEEDS USER INPUT\]",
    r"\[DATA REQUIRED\]",
    r"\[SOURCE REQUIRED\]",
    r"\[RESULT REQUIRED\]",
    r"\[VERIFICATION REQUIRED\]",
    r"\[PERLU VERIFIKASI\]",
]

NARRATIVE_STOPWORDS = {
    "tahun", "periode", "data", "sistem", "bab", "tabel", "gambar", "pasal",
    "undang", "peraturan", "permendikbud", "permendikbudristek", "versi",
    "edisi", "bulan", "januari", "februari", "maret", "april", "mei", "juni",
    "juli", "agustus", "september", "oktober", "november", "desember", "sk",
    "nomor", "no", "hal", "halaman", "skripsi", "jurnal", "program", "studi",
}

NARRATIVE_PREFIX_WORDS = {
    "menurut", "berdasarkan", "dalam", "pada", "oleh", "dari", "sesuai",
    "sejalan", "sebagaimana", "seperti", "penelitian", "studi", "hasil",
    "temuan", "kajian", "teori", "metode", "pendapat", "pandangan", "buku",
    "artikel", "jurnal", "according", "in", "by", "from",
}


def _strip_ignored_markdown_regions(text):
    """Menghapus komentar HTML, blok kode, rumus LaTeX, dan tautan Markdown sebelum scanning teks."""
    cleaned = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    cleaned = re.sub(r"```.*?```", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"\$\$.*?\$\$", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"!\[[^\]]*\]\([^\)]*\)", "", cleaned)
    cleaned = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", cleaned)
    return cleaned


def check_placeholders(draft_files, root_dir=None):
    """Mendeteksi tag placeholder eksplisit dan kurung siku template [...] yang belum diselesaikan."""
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    findings = []

    for fpath in draft_files:
        raw = Path(fpath).read_text(encoding="utf-8")
        # Ganti region yang diabaikan dengan spasi/baris baru sepadan per-baris
        cleaned = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), raw, flags=re.DOTALL)
        cleaned = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), cleaned, flags=re.DOTALL)
        lines = cleaned.splitlines()

        for l_num, line in enumerate(lines, start=1):
            matched_line = False
            for pat in EXPLICIT_PLACEHOLDER_PATTERNS:
                if re.search(pat, line):
                    findings.append({
                        "file": os.path.basename(fpath),
                        "line": l_num,
                        "tag": pat.replace("\\", ""),
                        "snippet": line.strip()[:90],
                    })
                    matched_line = True
                    break
            if matched_line:
                continue

            # Abaikan image/link markdown saat mencari template [...]
            line_no_links = re.sub(r"!?\[[^\]]*\]\([^\)]*\)", "", line)
            for m in re.finditer(r"\[([A-Za-z][^\[\]\n]{2,80})\]", line_no_links):
                inner = m.group(1).strip()
                # Abaikan singkatan umum seperti [S1] atau [PDF] jika pendek uppercase 1 kata, tangkap frasa template
                if len(inner.split()) >= 2 or "input" in inner.lower() or "isi" in inner.lower() or "draf" in inner.lower() or "kata kunci" in inner.lower() or "keyword" in inner.lower():
                    findings.append({
                        "file": os.path.basename(fpath),
                        "line": l_num,
                        "tag": f"[{inner[:30]}]",
                        "snippet": line.strip()[:90],
                    })

    # Cek juga CONTEXT_SKRIPSI.txt dan config/thesis.yaml
    ctx_path = root / "CONTEXT_SKRIPSI.txt"
    if ctx_path.exists():
        for l_num, line in enumerate(ctx_path.read_text(encoding="utf-8").splitlines(), start=1):
            if "[NEEDS USER INPUT]" in line:
                findings.append({
                    "file": "CONTEXT_SKRIPSI.txt",
                    "line": l_num,
                    "tag": "[NEEDS USER INPUT]",
                    "snippet": line.strip()[:90],
                })

    thesis_yaml = root / "config" / "thesis.yaml"
    if thesis_yaml.exists():
        try:
            tdata = (yaml.safe_load(thesis_yaml.read_text(encoding="utf-8")) or {}).get("thesis", {})
            for k, v in tdata.items():
                vs = str(v or "").strip()
                if vs.startswith("[") and vs.endswith("]"):
                    findings.append({
                        "file": "config/thesis.yaml",
                        "line": 1,
                        "tag": f"{k}={vs}",
                        "snippet": f"{k}: {vs}"[:90],
                    })
        except Exception:
            pass

    return findings


def check_ieee_citations(draft_files):
    """Mendeteksi pelanggaran sitasi numerik gaya IEEE seperti [1], [2, 3], [1]-[3]."""
    violations = []
    for fpath in draft_files:
        raw = Path(fpath).read_text(encoding="utf-8")
        cleaned = _strip_ignored_markdown_regions(raw)
        for l_num, line in enumerate(cleaned.splitlines(), start=1):
            # Abaikan baris tabel markdown untuk angka array
            if line.strip().startswith("|"):
                continue
            for m in re.finditer(r"(?<!\!)\[(\d{1,3}(?:\s*[-,]\s*\d{1,3})*)\]", line):
                violations.append({
                    "file": os.path.basename(fpath),
                    "line": l_num,
                    "token": m.group(0),
                    "snippet": line.strip()[:80],
                })
    return violations


def extract_citations(draft_files):
    """
    Mengekstraksi sitasi Harvard baik format kurung '(Nama, 20xx)'
    maupun format naratif 'Nama (20xx)' dari seluruh berkas bab utama.
    """
    paren_pattern = r"\(([A-Z][a-zA-Z\s\.\,\-&]+?),\s*([12][09][0-9]{2}[a-z]?)\)"
    narr_pattern = r"\b([A-Z][a-zA-Z\.\-]+(?:\s+(?:dan|&|et\s+al\.|dkk\.|[A-Z][a-zA-Z\.\-]+)){0,3})\s*\(([12][09][0-9]{2}[a-z]?)\)"

    citations = set()
    for fpath in draft_files:
        bname = os.path.basename(fpath)
        if bname.startswith("00_") or bname.startswith("07_") or bname.startswith("08_"):
            continue
        raw = Path(fpath).read_text(encoding="utf-8")
        cleaned = _strip_ignored_markdown_regions(raw)

        for author, year in re.findall(paren_pattern, cleaned):
            a_clean = author.strip()
            if not a_clean.lower().startswith(("tabel", "gambar", "bab")):
                citations.add((a_clean, year.strip()))

        for author, year in re.findall(narr_pattern, cleaned):
            words = author.strip().split()
            while words and words[0].lower().rstrip(".,:") in NARRATIVE_PREFIX_WORDS:
                words.pop(0)
            if not words:
                continue
            a_clean = " ".join(words).strip()
            first_word = a_clean.split()[0].lower().rstrip(".")
            if first_word in NARRATIVE_STOPWORDS:
                continue
            citations.add((a_clean, year.strip()))

    return citations


def _author_matches_entry(cited_author, entry_text):
    """Mencocokkan nama belakang utama penulis sitasi dengan teks entri daftar pustaka / registry."""
    tokens = [t.strip(".,") for t in re.split(r"[\s,&]+", cited_author) if t.strip(".,") not in {"dan", "et", "al", "dkk", ""}]
    if not tokens:
        return False
    low_entry = entry_text.lower()
    # Pastikan kata kunci nama utama (surname / token >= 3 huruf) ada di entri
    meaningful = [t.lower() for t in tokens if len(t) >= 3]
    if not meaningful:
        meaningful = [tokens[0].lower()]
    return any(tok in low_entry for tok in meaningful)


def check_references_catalog(
    citations,
    catalog_path="REFERENSI/index.md",
    bib_path="REFERENSI/bibliography.bib",
    reg_path="REFERENSI/reference_registry.yaml",
    dp_path="drafts/07_DAFTAR_PUSTAKA.md",
    root_dir=None,
):
    """
    Memeriksa orphan citations dua arah:
    1. Setiap sitasi di BAB I-VI harus ada di reference_registry.yaml berstatus VERIFIED/USED
       (atau fallback katalog jika registry kosong pada test lama) DAN ada di 07_DAFTAR_PUSTAKA.md.
    2. Setiap entri di 07_DAFTAR_PUSTAKA.md harus disitasi minimal sekali di BAB I-VI.
    """
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    reg_file = root / reg_path
    dp_file = root / dp_path
    cat_file = root / catalog_path
    bib_file = root / bib_path

    reg_refs = []
    if reg_file.exists():
        try:
            reg_refs = (yaml.safe_load(reg_file.read_text(encoding="utf-8")) or {}).get("references", []) or []
        except Exception:
            reg_refs = []

    citable_refs = [r for r in reg_refs if str(r.get("status", "")).upper() in {"VERIFIED", "USED"}]
    combined_fallback = ""
    for p in (cat_file, bib_file):
        if p.exists():
            combined_fallback += p.read_text(encoding="utf-8") + "\n"

    dp_entries = []
    if dp_file.exists():
        dp_clean = _strip_ignored_markdown_regions(dp_file.read_text(encoding="utf-8"))
        for line in dp_clean.splitlines():
            s = line.strip()
            if not s or s.startswith("#") or s.startswith("["):
                continue
            dp_entries.append(s)

    missing = []
    unverified = []
    for author, year in sorted(citations):
        year_base = re.sub(r"[a-z]$", "", year)
        if reg_refs:
            matched_citable = any(
                str(r.get("year", "")) == year_base
                and _author_matches_entry(author, " ".join(r.get("authors", [])))
                for r in citable_refs
            )
            matched_any = any(
                str(r.get("year", "")) == year_base
                and _author_matches_entry(author, " ".join(r.get("authors", [])))
                for r in reg_refs
            )
            if not matched_any:
                missing.append(f"{author} ({year})")
            elif not matched_citable:
                unverified.append(f"{author} ({year})")
        else:
            if not combined_fallback or not _author_matches_entry(author, combined_fallback) or year_base not in combined_fallback:
                missing.append(f"{author} ({year})")

        if dp_file.exists():
            in_dp = any(year_base in e and _author_matches_entry(author, e) for e in dp_entries)
            if not in_dp and f"{author} ({year})" not in missing:
                missing.append(f"{author} ({year}) [tidak ada di 07_DAFTAR_PUSTAKA.md]")

    orphan_bibliography = []
    for entry in dp_entries:
        # Cek apakah ada sitasi yang cocok dengan entri daftar pustaka ini
        m_yr = re.search(r"\b([12][09][0-9]{2})\b", entry)
        eyear = m_yr.group(1) if m_yr else ""
        cited = any(
            re.sub(r"[a-z]$", "", y) == eyear and _author_matches_entry(a, entry)
            for a, y in citations
        )
        if not cited:
            orphan_bibliography.append(entry[:80])

    return {
        "catalog_exists": reg_file.exists() or cat_file.exists(),
        "missing_citations": missing,
        "unverified_citations": unverified,
        "orphan_bibliography": orphan_bibliography,
    }


def check_pdf_taxonomy(pdf_root="REFERENSI/pdf"):
    """Memeriksa taksonomi repositori PDF referensi."""
    if not os.path.exists(pdf_root):
        return {"exists": False, "categories": {}, "total_pdfs": 0}

    categories = ["belum_diverifikasi", "jurnal", "buku", "prosiding", "laporan_resmi", "skripsi_tesis"]
    cat_counts = {}
    total_pdfs = 0
    for cat in categories:
        cat_dir = os.path.join(pdf_root, cat)
        if os.path.exists(cat_dir):
            pdfs = [f for f in os.listdir(cat_dir) if f.lower().endswith(".pdf")]
            cat_counts[cat] = len(pdfs)
            total_pdfs += len(pdfs)
        else:
            cat_counts[cat] = 0

    return {"exists": True, "categories": cat_counts, "total_pdfs": total_pdfs}


def check_config_integrity(config_dir="config"):
    """Memeriksa keberadaan, validitas YAML, dan kepatuhan spasi paragraf 1.5 di document.yaml."""
    expected_files = ["thesis.yaml", "document.yaml", "chapters.yaml"]
    results = {}
    all_valid = True
    for ef in expected_files:
        cpath = os.path.join(config_dir, ef)
        if not os.path.exists(cpath):
            results[ef] = "TIDAK DITEMUKAN"
            all_valid = False
        else:
            try:
                with open(cpath, "r", encoding="utf-8") as f:
                    parsed = yaml.safe_load(f)
                if ef == "document.yaml":
                    spacing = (parsed or {}).get("document", {}).get("line_spacing")
                    if spacing != 1.5:
                        results[ef] = f"TIDAK SESUAI (line_spacing={spacing}, wajib 1.5)"
                        all_valid = False
                        continue
                results[ef] = "VALID"
            except Exception as e:
                results[ef] = f"ERROR YAML: {e}"
                all_valid = False
    return {"all_valid": all_valid, "details": results}


def check_image_assets(draft_files, root_dir=None):
    """Memverifikasi bahwa semua path gambar di markdown benar-benar ada di disk (mengabaikan komentar HTML)."""
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    missing_images = []
    img_pattern = r"!\[(.*?)\]\((.*?)\)"
    for fpath in draft_files:
        content = Path(fpath).read_text(encoding="utf-8")
        clean_content = re.sub(r"<!--.*?-->", "", content, flags=re.DOTALL)
        matches = re.findall(img_pattern, clean_content)
        for caption, img_rel_path in matches:
            p = Path(img_rel_path)
            img_abs = p if p.is_absolute() else (root / p)
            if not img_abs.exists():
                missing_images.append({
                    "file": os.path.basename(fpath),
                    "caption": caption,
                    "path": img_rel_path,
                })
    return missing_images


def check_bullet_points(draft_files):
    """Mendeteksi pelanggaran aturan anti-bullet (simbol -, *, • di awal baris rincian)."""
    bullet_findings = []
    for fpath in draft_files:
        raw = Path(fpath).read_text(encoding="utf-8")
        cleaned = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), raw, flags=re.DOTALL)
        cleaned = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), cleaned, flags=re.DOTALL)
        for l_num, line in enumerate(cleaned.splitlines(), start=1):
            if re.match(r"^\s*[\-\*•]\s+", line):
                bullet_findings.append({
                    "file": os.path.basename(fpath),
                    "line": l_num,
                    "snippet": line.strip()[:80],
                })
    return bullet_findings


def calculate_word_and_page_count(draft_files):
    """Menghitung total kata bersih (tanpa komentar HTML) dan perkiraan halaman (~300 kata / hal spasi 1.5)."""
    total_words = 0
    per_file = {}
    for fpath in draft_files:
        raw = Path(fpath).read_text(encoding="utf-8")
        cleaned = re.sub(r"<!--.*?-->", "", raw, flags=re.DOTALL)
        words = len(cleaned.split())
        total_words += words
        per_file[os.path.basename(fpath)] = words

    est_pages = round(total_words / 300, 1)
    return total_words, est_pages, per_file


def check_active_word_sync(root_dir=None):
    """Memeriksa apakah workspace/skripsi_aktif.docx memiliki komentar/Track Changes/editan belum di-pull."""
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    active = root / "workspace" / "skripsi_aktif.docx"
    if not active.exists():
        return {"exists": False, "clean": True, "comments": 0, "tracked_changes": 0, "unpulled_changes": 0}
    try:
        from docx_sync import diff_against_snapshot
        res = diff_against_snapshot(active, root_dir=root, save_reports=False)
        n_com = len(res.get("comments", []))
        n_tc = len(res.get("tracked_changes", []))
        n_ch = len(res.get("changes", []))
        return {
            "exists": True,
            "clean": (n_com == 0 and n_tc == 0 and n_ch == 0),
            "comments": n_com,
            "tracked_changes": n_tc,
            "unpulled_changes": n_ch,
            "summary": res.get("summary", ""),
        }
    except Exception as e:
        return {"exists": True, "clean": False, "comments": 0, "tracked_changes": 0, "unpulled_changes": 0, "error": str(e)}


def update_progress_log(draft_files, file_breakdown, words, pages, status_passed, placeholders, root_dir=None):
    """Memperbarui AI_program/logs/progress.json secara otomatis berdasarkan hasil audit terkini."""
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    prog_path = root / "AI_program" / "logs" / "progress.json"
    prog_path.parent.mkdir(parents=True, exist_ok=True)

    ph_files = {p["file"] for p in placeholders}
    sections = {}
    completed = 0
    in_prog = 0
    not_started = 0

    for fpath in draft_files:
        fname = os.path.basename(fpath)
        key = os.path.splitext(fname)[0]
        wc = file_breakdown.get(fname, 0)
        has_ph = fname in ph_files
        if wc == 0:
            st = "NOT_STARTED"
            not_started += 1
        elif has_ph:
            st = "TEMPLATE_READY"
            not_started += 1
        elif status_passed:
            st = "READY"
            completed += 1
        else:
            st = "IN_PROGRESS"
            in_prog += 1

        sections[key] = {
            "file": f"drafts/{fname}",
            "status": st,
            "word_count": wc,
            "qa_status": "PASSED" if (not has_ph and status_passed) else ("NEEDS_INPUT" if has_ph else "REVIEW"),
        }

    payload = {
        "project_title": "SKRIPSI INFORMATIKA UNIVERSITAS ALMUSLIM",
        "academic_structure": "6 BAB (STANDAR RESMI FIKOM UNIVERSITAS ALMUSLIM)",
        "workflow_mode": "HYBRID_LIVE_WORD_v4",
        "last_updated": datetime.datetime.now().isoformat(timespec="seconds"),
        "status_summary": {
            "total_sections": len(sections),
            "completed_sections": completed,
            "in_progress_sections": in_prog,
            "not_started_sections": not_started,
            "total_word_count": words,
            "estimated_pages": pages,
            "target_page_minimum": 80,
            "qa_passed": status_passed,
        },
        "sections": sections,
    }
    prog_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def run_qa_audit(save_report=True, root_dir=None):
    """Menjalankan inspeksi Quality Assurance menyeluruh dan mengekspor laporan + progress.json."""
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    logs = []

    def log(msg=""):
        print(msg)
        logs.append(msg)

    log("=" * 70)
    log("AI AGENT MASTER QUALITY AUDIT (PRE-FLIGHT CHECK v3.0)")
    log("Universitas Almuslim - Fakultas Ilmu Komputer")
    log("=" * 70)

    draft_files = sorted(glob.glob(str(root / "drafts" / "*.md")))
    if not draft_files:
        log("[-] Tidak ada berkas draf di folder drafts/")
        return False

    # 1. Cek Placeholder
    placeholders = check_placeholders(draft_files, root_dir=root)
    log("\n[1] PENGUJIAN PLACEHOLDER (DRAFTS, CONTEXT, & CONFIG):")
    if placeholders:
        log(f"    [!] Ditemukan {len(placeholders)} placeholder yang masih membutuhkan input:")
        for p in placeholders[:6]:
            log(f"        - {p['file']}:{p['line']} [{p['tag']}] {p['snippet']}")
        if len(placeholders) > 6:
            log(f"        ... dan {len(placeholders) - 6} placeholder lainnya.")
    else:
        log("    [+] Bersih! 0 placeholder ditemukan.")

    # 2. Cek Sitasi Harvard, Larangan IEEE, & Orphan Bibliography
    citations = extract_citations(draft_files)
    ieee_hits = check_ieee_citations(draft_files)
    ref_check = check_references_catalog(citations, root_dir=root)
    log("\n[2] PENGUJIAN SITASI HARVARD, LARANGAN IEEE & ORPHAN BIBLIOGRAPHY:")
    log(f"    - Total sitasi Harvard terdeteksi di BAB I-VI: {len(citations)}")
    if ieee_hits:
        log(f"    [!] PELANGGARAN IEEE: Ditemukan {len(ieee_hits)} sitasi angka gaya IEEE:")
        for ih in ieee_hits[:5]:
            log(f"        - {ih['file']}:{ih['line']} {ih['token']} -> {ih['snippet']}")
    if ref_check["missing_citations"]:
        log(f"    [!] Sitasi tidak terdaftar / tidak ada di Daftar Pustaka ({len(ref_check['missing_citations'])}):")
        for mc in ref_check["missing_citations"][:5]:
            log(f"        - {mc}")
    if ref_check["unverified_citations"]:
        log(f"    [!] Sitasi belum berstatus VERIFIED/USED ({len(ref_check['unverified_citations'])}):")
        for uc in ref_check["unverified_citations"][:5]:
            log(f"        - {uc}")
    if ref_check["orphan_bibliography"]:
        log(f"    [!] Entri Daftar Pustaka belum disitasi di BAB I-VI ({len(ref_check['orphan_bibliography'])}):")
        for ob in ref_check["orphan_bibliography"][:5]:
            log(f"        - {ob}")
    if not (ieee_hits or ref_check["missing_citations"] or ref_check["unverified_citations"] or ref_check["orphan_bibliography"]):
        log("    [+] Seluruh sitasi Harvard valid, terverifikasi, dan bebas orphan bibliography.")

    # 3. Cek Gambar & Diagram
    missing_imgs = check_image_assets(draft_files, root_dir=root)
    log("\n[3] PENGUJIAN ASSET GAMBAR/DIAGRAM:")
    if missing_imgs:
        log(f"    [!] Ditemukan {len(missing_imgs)} file gambar yang tidak ditemukan di disk:")
        for mi in missing_imgs:
            log(f"        - {mi['caption']} -> {mi['path']} (dari {mi['file']})")
    else:
        log("    [+] Seluruh file gambar/diagram terverifikasi ada secara fisik.")

    # 4. Cek Tebal Halaman
    words, pages, file_breakdown = calculate_word_and_page_count(draft_files)
    log("\n[4] ESTIMASI KETEBALAN NASKAH (TARGET MINIMAL: 80 HALAMAN):")
    log(f"    - Total Kata (bersih komentar): {words:,} kata")
    log(f"    - Estimasi Halaman Word (spasi 1.5): ~{pages} halaman")
    log("    - Rincian per bab:")
    for fn, wc in file_breakdown.items():
        log(f"        * {fn:24s}: {wc:,} kata")

    # 5. Cek Aturan Anti-Bullet
    bullets = check_bullet_points(draft_files)
    log("\n[5] PENGUJIAN ATURAN ANTI-BULLET (STRICT ANTI-BULLET RULE):")
    if bullets:
        log(f"    [!] Ditemukan {len(bullets)} pelanggaran simbol bullet points (*, -, •):")
        for b in bullets[:5]:
            log(f"        - {b['file']}:{b['line']} -> {b['snippet']}")
    else:
        log("    [+] Bersih! 0 simbol bullet ditemukan (100% alfanumerik bertingkat).")

    # 6. Cek Taksonomi PDF Referensi & Registry
    pdf_info = check_pdf_taxonomy(str(root / "REFERENSI" / "pdf"))
    log("\n[6] PENGUJIAN TAKSONOMI FOLDER PDF & REGISTRY:")
    if pdf_info["exists"]:
        log(f"    [+] Direktori REFERENSI/pdf/ terverifikasi ({pdf_info['total_pdfs']} berkas PDF fisik):")
        for cat, cnt in pdf_info["categories"].items():
            log(f"        * {cat:20s}: {cnt} berkas")
    else:
        log("    [-] Direktori REFERENSI/pdf/ tidak ditemukan.")

    # 7. Cek Konfigurasi YAML
    conf_check = check_config_integrity(str(root / "config"))
    log("\n[7] PENGUJIAN KONFIGURASI PROYEK YAML (config/):")
    for fname, stat in conf_check["details"].items():
        icon = "[+]" if stat == "VALID" else "[-]"
        log(f"    {icon} {fname:20s}: {stat}")

    # 8. Cek Sinkronisasi Word Aktif
    word_sync = check_active_word_sync(root_dir=root)
    log("\n[8] PENGUJIAN SINKRONISASI WORD AKTIF (skripsi_aktif.docx):")
    if not word_sync["exists"]:
        log("    [*] workspace/skripsi_aktif.docx belum di-bootstrap (gunakan build_skripsi.py --bootstrap saat siap).")
    elif word_sync["clean"]:
        log("    [+] Bersih! Tidak ada komentar menggantung, Track Changes, atau editan manual belum di-pull.")
    else:
        log(f"    [!] Perlu tindak lanjut pada skripsi_aktif.docx: {word_sync.get('summary', '')}")

    status = (
        len(placeholders) == 0
        and len(ieee_hits) == 0
        and len(ref_check["missing_citations"]) == 0
        and len(ref_check["unverified_citations"]) == 0
        and len(ref_check["orphan_bibliography"]) == 0
        and len(missing_imgs) == 0
        and pages >= 80
        and len(bullets) == 0
        and conf_check["all_valid"]
        and word_sync["clean"]
    )

    log("\n" + "=" * 70)
    if status:
        log("[PASSED] STATUS KELAYAKAN QUALITY GATE: LOLOS (SIAP RELEASE)")
    else:
        log("[REVIEW] STATUS: BELUM LOLOS QUALITY GATE (PERLU PENYELESAIAN ITEM DI ATAS)")
    log("=" * 70)

    if save_report:
        update_progress_log(draft_files, file_breakdown, words, pages, status, placeholders, root_dir=root)
        rep_dir = root / "workspace" / "reports"
        rep_dir.mkdir(parents=True, exist_ok=True)
        txt_path = rep_dir / "qa_audit_report.txt"
        txt_path.write_text("\n".join(logs) + "\n", encoding="utf-8")

        json_path = rep_dir / "qa_audit_report.json"
        report_data = {
            "version": "3.0",
            "status": "PASSED" if status else "REVIEW",
            "placeholders_count": len(placeholders),
            "ieee_violations_count": len(ieee_hits),
            "missing_citations_count": len(ref_check["missing_citations"]),
            "unverified_citations_count": len(ref_check["unverified_citations"]),
            "orphan_bibliography_count": len(ref_check["orphan_bibliography"]),
            "missing_images_count": len(missing_imgs),
            "total_words": words,
            "estimated_pages": pages,
            "bullet_violations_count": len(bullets),
            "pdf_taxonomy": pdf_info,
            "config_valid": conf_check["all_valid"],
            "config_details": conf_check["details"],
            "active_word_sync": word_sync,
        }
        json_path.write_text(json.dumps(report_data, indent=2, ensure_ascii=False), encoding="utf-8")
        print("\n[+] Laporan audit QA v3.0 & progress.json diperbarui:")
        print(f"    - {txt_path}")
        print(f"    - {json_path}")

    return status


if __name__ == "__main__":
    ok = run_qa_audit()
    sys.exit(0 if ok else 1)
