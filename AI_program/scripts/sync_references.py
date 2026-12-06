"""
SYNC REFERENCES MODULE - SINGLE SOURCE OF TRUTH KATALOG PUSTAKA
Universitas Almuslim - Fakultas Ilmu Komputer - Program Studi Informatika
SOP: SOP_REFERENSI.md & AGENTS.md (Prinsip NO SOURCE, NO CLAIM)

Mengelola REFERENSI/reference_registry.yaml sebagai sumber tunggal untuk menghasilkan:
1. REFERENSI/index.md (Tabel katalog status DISCOVERED -> USED)
2. REFERENSI/bibliography.bib (Format BibTeX untuk Mendeley/Zotero)
3. drafts/07_DAFTAR_PUSTAKA.md (Format Harvard alfabetis resmi Almuslim untuk sumber VERIFIED/USED)
"""

import argparse
import datetime
import re
import sys
from pathlib import Path
import yaml

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
VALID_STATUSES = {"DISCOVERED", "DOWNLOADED", "READ", "VERIFIED", "USED", "REJECTED"}
CITABLE_STATUSES = {"VERIFIED", "USED"}


def load_registry(root_dir=None):
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    reg_path = root / "REFERENSI" / "reference_registry.yaml"
    if not reg_path.exists():
        return {"references": []}
    data = yaml.safe_load(reg_path.read_text(encoding="utf-8")) or {}
    if not isinstance(data.get("references"), list):
        data["references"] = []
    return data


def save_registry(data, root_dir=None):
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    reg_path = root / "REFERENSI" / "reference_registry.yaml"
    reg_path.parent.mkdir(parents=True, exist_ok=True)
    header = (
        "# REFERENCE REGISTRY (SINGLE SOURCE OF TRUTH - YAML FORMAT)\n"
        "# Siklus Status: DISCOVERED -> DOWNLOADED -> READ -> VERIFIED -> USED (atau REJECTED)\n"
        "# Jalankan: python AI_program/scripts/sync_references.py sync\n\n"
    )
    reg_path.write_text(header + yaml.dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


def validate_registry_integrity(root_dir=None):
    """
    Memvalidasi integritas status referensi terhadap bukti fisik PDF / DOI online.
    Mengembalikan dict {valid: bool, errors: list[str], warnings: list[str], count: int}.
    """
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    data = load_registry(root)
    refs = data.get("references", [])
    errors = []
    warnings = []
    seen_ids = set()
    seen_keys = set()

    for r in refs:
        rid = str(r.get("id", "")).strip()
        ckey = str(r.get("cite_key", "")).strip()
        status = str(r.get("status", "DISCOVERED")).strip().upper()
        pdf_path = str(r.get("pdf_path") or "").strip()
        doi = str(r.get("doi") or "").strip()
        url = str(r.get("url") or "").strip()
        verified_online = bool(r.get("verified_online", False))

        if not rid:
            errors.append("Terdapat entri referensi tanpa ID.")
        elif rid in seen_ids:
            errors.append(f"ID referensi duplikat: {rid}")
        seen_ids.add(rid)

        if ckey:
            if ckey in seen_keys:
                errors.append(f"cite_key duplikat: {ckey}")
            seen_keys.add(ckey)

        if status not in VALID_STATUSES:
            errors.append(f"{rid}: Status tidak dikenal '{status}'.")

        if status in {"DOWNLOADED", "READ", "VERIFIED", "USED"}:
            if pdf_path:
                full_pdf = root / pdf_path
                if not full_pdf.exists():
                    errors.append(f"{rid}: Berstatus {status}, tetapi file PDF tidak ditemukan di '{pdf_path}'.")
            elif status in CITABLE_STATUSES:
                if not (verified_online and (doi or url)):
                    errors.append(
                        f"{rid}: Berstatus {status} tanpa pdf_path fisik dan tanpa verified_online=true + DOI/URL."
                    )
            else:
                warnings.append(f"{rid}: Berstatus {status} tanpa pdf_path.")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "count": len(refs),
    }


def _split_name_for_harvard(full_name):
    """Mengubah 'Efraim Turban' atau 'Turban, Efraim' -> ('Turban', 'E.')"""
    name = full_name.strip()
    if not name:
        return ("Anonim", "")
    if "," in name:
        last, rest = [x.strip() for x in name.split(",", 1)]
        initials = " ".join(f"{w[0].upper()}." for w in rest.split() if w)
        return (last, initials)
    parts = name.split()
    if len(parts) == 1:
        return (parts[0], "")
    last = parts[-1]
    initials = " ".join(f"{w[0].upper()}." for w in parts[:-1] if w)
    return (last, initials)


def format_harvard_authors(authors):
    """Memformat daftar penulis ke gaya Harvard: 'Turban, E., Aronson, J. E., & Liang, T. P.'"""
    if not authors:
        return "Anonim"
    formatted = []
    for a in authors:
        last, ini = _split_name_for_harvard(a)
        formatted.append(f"{last}, {ini}".strip(", "))
    if len(formatted) == 1:
        return formatted[0]
    if len(formatted) == 2:
        return f"{formatted[0]}, & {formatted[1]}"
    return ", ".join(formatted[:-1]) + f", & {formatted[-1]}"


def format_harvard_entry(ref):
    """Menyusun satu entri Daftar Pustaka gaya Harvard resmi FIKOM Universitas Almuslim."""
    authors_str = format_harvard_authors(ref.get("authors", []))
    year = ref.get("year", "n.d.")
    title = str(ref.get("title", "")).strip().rstrip(".")
    rtype = str(ref.get("type", "jurnal")).lower().strip()

    if rtype == "buku":
        edition = str(ref.get("edition") or "").strip()
        city = str(ref.get("city") or "").strip()
        pub = str(ref.get("publisher") or "").strip()
        ed_part = f" {edition}." if edition else ""
        loc_part = f" {city}: {pub}." if (city and pub) else (f" {pub}." if pub else "")
        return f"{authors_str} {year}. *{title}*.{ed_part}{loc_part}".strip()

    if rtype in {"jurnal", "prosiding"}:
        journal = str(ref.get("journal") or ref.get("publisher") or "").strip()
        vol = str(ref.get("volume") or "").strip()
        issue = str(ref.get("issue") or "").strip()
        pages = str(ref.get("pages") or "").strip()
        doi = str(ref.get("doi") or "").strip()

        meta_parts = []
        if journal:
            meta_parts.append(f"*{journal}*")
        if vol and issue:
            meta_parts.append(f"{vol}({issue})")
        elif vol:
            meta_parts.append(f"{vol}")
        if pages:
            meta_parts.append(f"hlm. {pages}")
        meta_str = ", ".join(meta_parts)
        doi_str = f" DOI: {doi}." if doi else ""
        if meta_str:
            return f"{authors_str} {year}. {title}. {meta_str}.{doi_str}".strip()
        return f"{authors_str} {year}. {title}.{doi_str}".strip()

    # laporan_resmi / skripsi_tesis / lainnya
    pub = str(ref.get("publisher") or "").strip()
    url = str(ref.get("url") or "").strip()
    pub_part = f" {pub}." if pub else ""
    url_part = f" Tersedia pada: {url}." if url else ""
    return f"{authors_str} {year}. *{title}*.{pub_part}{url_part}".strip()


def _sort_key_harvard(ref):
    authors = ref.get("authors", [])
    first = authors[0] if authors else "Anonim"
    last, _ = _split_name_for_harvard(first)
    return (last.lower(), str(ref.get("year", "")), str(ref.get("title", "")).lower())


def generate_index_md(refs):
    lines = [
        "# MASTER INDEX REFERENSI PENELITIAN SKRIPSI",
        "",
        "Katalog ini dihasilkan otomatis dari `REFERENSI/reference_registry.yaml` (*Single Source of Truth*).",
        "",
        "> [!IMPORTANT]",
        "> **PRINSIP UTAMA: NO SOURCE, NO CLAIM.**  ",
        "> Hanya referensi yang berstatus **`VERIFIED`** atau **`USED`** yang boleh dijadikan dasar sitasi dan klaim ilmiah dalam naskah.  ",
        "> Dilarang keras mengarang nama penulis, tahun, judul jurnal, DOI, atau URL.",
        "",
        "---",
        "",
        "## 1. Status Siklus Hidup Referensi",
        "1. **`DISCOVERED`** : Sumber ditemukan dari hasil pencarian (belum diunduh / belum dibaca utuh).",
        "2. **`DOWNLOADED`** : Berkas naskah utuh (PDF) telah tersimpan di folder `REFERENSI/pdf/`.",
        "3. **`READ`** : Telah dibaca dan dianalisis isi metodologi dan temuannya.",
        "4. **`VERIFIED`** : Telah dicocokkan kebenarannya dengan klaim ilmiah yang akan ditulis.",
        "5. **`USED`** : Telah resmi disitasi pada naskah skripsi dan tercantum pada Daftar Pustaka.",
        "6. **`REJECTED`** : Ditolak karena tidak kredibel, tidak relevan, atau tidak valid.",
        "",
        "---",
        "",
        "## 2. Tabel Katalog Referensi",
        "",
        "| ID | Judul Publikasi | Penulis | Tahun | Jenis Sumber | DOI / URL | File PDF | Status | Digunakan Untuk | Catatan Kunci |",
        "|:---:|:---|:---|:---:|:---:|:---|:---|:---:|:---|:---|",
    ]

    if not refs:
        lines.append(
            "| REF-001 | *(Belum ada referensi terdaftar)* | - | - | - | - | - | `DISCOVERED` | - | Gunakan `sync_references.py add` atau MCP `mendeley` |"
        )
    else:
        for r in refs:
            rid = r.get("id", "-")
            title = str(r.get("title", "-")).replace("|", "\\|")
            authors = ", ".join(r.get("authors", [])) or "-"
            year = r.get("year", "-")
            rtype = r.get("type", "-")
            doi_url = r.get("doi") or r.get("url") or "-"
            pdf_p = r.get("pdf_path") or "-"
            status = r.get("status", "DISCOVERED")
            cited_in = ", ".join(r.get("cited_in", [])) or "-"
            notes = str(r.get("key_findings", "-")).replace("|", "\\|")
            lines.append(
                f"| {rid} | {title} | {authors} | {year} | {rtype} | {doi_url} | {pdf_p} | `{status}` | {cited_in} | {notes} |"
            )

    lines.extend(["", "---", "", "## 3. Log Verifikasi Sumber"])
    verified_refs = [r for r in refs if str(r.get("status", "")).upper() in CITABLE_STATUSES]
    if not verified_refs:
        lines.append("1. *(Belum ada sumber berstatus VERIFIED/USED — menunggu pengumpulan dan verifikasi pustaka nyata)*")
    else:
        for idx, r in enumerate(verified_refs, start=1):
            vdate = r.get("verified_date") or "-"
            vby = r.get("verified_by") or "Mahasiswa/Agent"
            lines.append(f"{idx}. **{r.get('id')}** ({r.get('cite_key', '')}) — Diverifikasi pada `{vdate}` oleh `{vby}`.")

    return "\n".join(lines) + "\n"


def generate_bibliography_bib(refs):
    header = [
        "% BIBLIOGRAPHY MASTER FILE (BIBTEX FORMAT)",
        "% Dihasilkan otomatis dari REFERENSI/reference_registry.yaml",
        "% Kompatibel 100% dengan Mendeley, Zotero, dan JabRef.",
        "",
    ]
    if not refs:
        header.append("% (Belum ada entri referensi terdaftar)")
        return "\n".join(header) + "\n"

    entries = []
    for r in refs:
        rtype = str(r.get("type", "jurnal")).lower()
        bib_type = {
            "buku": "book",
            "jurnal": "article",
            "prosiding": "inproceedings",
        }.get(rtype, "misc")
        ckey = r.get("cite_key") or re.sub(r"[^a-zA-Z0-9]", "", str(r.get("id", "ref")).lower())
        authors = " and ".join(r.get("authors", ["Anonim"]))
        fields = [
            f"  author    = {{{authors}}}",
            f"  title     = {{{r.get('title', '')}}}",
            f"  year      = {{{r.get('year', '')}}}",
        ]
        if bib_type == "article" and r.get("journal"):
            fields.append(f"  journal   = {{{r['journal']}}}")
        elif bib_type == "inproceedings" and r.get("journal"):
            fields.append(f"  booktitle = {{{r['journal']}}}")
        if r.get("volume"):
            fields.append(f"  volume    = {{{r['volume']}}}")
        if r.get("issue"):
            fields.append(f"  number    = {{{r['issue']}}}")
        if r.get("pages"):
            fields.append(f"  pages     = {{{r['pages']}}}")
        if r.get("publisher"):
            fields.append(f"  publisher = {{{r['publisher']}}}")
        if r.get("edition"):
            fields.append(f"  edition   = {{{r['edition']}}}")
        if r.get("city"):
            fields.append(f"  address   = {{{r['city']}}}")
        if r.get("doi"):
            fields.append(f"  doi       = {{{r['doi']}}}")
        if r.get("url"):
            fields.append(f"  url       = {{{r['url']}}}")

        entries.append(f"@{bib_type}{{{ckey},\n" + ",\n".join(fields) + "\n}")

    return "\n".join(header) + "\n\n".join(entries) + "\n"


def generate_daftar_pustaka_md(refs):
    lines = [
        "# DAFTAR PUSTAKA",
        "<!-- PANDUAN PENULISAN DAFTAR PUSTAKA SISTEM HARVARD RESMI ALMUSLIM:",
        "1. Disusun secara alfabetis berdasarkan nama belakang pengarang pertama tanpa nomor urut.",
        "2. Format gantung (hanging indent 1.25 cm), spasi tunggal (1.0) dalam satu entri, dan spasi 1.5 antar-entri pustaka.",
        "3. Dihasilkan otomatis oleh AI_program/scripts/sync_references.py hanya untuk sumber berstatus VERIFIED atau USED.",
        "-->",
        "",
    ]
    citable = [r for r in refs if str(r.get("status", "")).upper() in CITABLE_STATUSES]
    if not citable:
        lines.append("[SOURCE REQUIRED] Daftar Pustaka Harvard alfabetis akan terisi otomatis dari `REFERENSI/reference_registry.yaml` setelah sumber berstatus `VERIFIED` atau `USED`.")
        return "\n".join(lines) + "\n"

    citable_sorted = sorted(citable, key=_sort_key_harvard)
    for r in citable_sorted:
        lines.append(format_harvard_entry(r))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def sync_all_reference_files(root_dir=None):
    """Menghasilkan index.md, bibliography.bib, dan drafts/07_DAFTAR_PUSTAKA.md dari reference_registry.yaml."""
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    data = load_registry(root)
    refs = data.get("references", [])

    (root / "REFERENSI" / "index.md").write_text(generate_index_md(refs), encoding="utf-8")
    (root / "REFERENSI" / "bibliography.bib").write_text(generate_bibliography_bib(refs), encoding="utf-8")

    dp_dir = root / "drafts"
    if dp_dir.exists():
        (dp_dir / "07_DAFTAR_PUSTAKA.md").write_text(generate_daftar_pustaka_md(refs), encoding="utf-8")

    return validate_registry_integrity(root)


def add_reference(
    title,
    authors,
    year,
    ref_type="jurnal",
    journal="",
    volume="",
    issue="",
    pages="",
    publisher="",
    doi="",
    url="",
    pdf_path="",
    status="DISCOVERED",
    key_findings="",
    root_dir=None,
):
    """Menambahkan satu entri referensi baru ke reference_registry.yaml dan menyinkronkan semua berkas."""
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    data = load_registry(root)
    refs = data["references"]

    # Hitung ID berikutnya
    max_num = 0
    for r in refs:
        m = re.match(r"REF-(\d+)", str(r.get("id", "")))
        if m:
            max_num = max(max_num, int(m.group(1)))
    new_id = f"REF-{max_num + 1:03d}"

    author_list = [a.strip() for a in authors.split(";") if a.strip()] if isinstance(authors, str) else list(authors)
    first_last, _ = _split_name_for_harvard(author_list[0] if author_list else "anonim")
    cite_key = re.sub(r"[^a-z0-9]", "", first_last.lower()) + str(year)

    # Hindari bentrok cite_key
    existing_keys = {r.get("cite_key") for r in refs}
    if cite_key in existing_keys:
        suffix = "b"
        while f"{cite_key}{suffix}" in existing_keys:
            suffix = chr(ord(suffix) + 1)
        cite_key = f"{cite_key}{suffix}"

    entry = {
        "id": new_id,
        "cite_key": cite_key,
        "title": title,
        "authors": author_list,
        "year": int(year) if str(year).isdigit() else year,
        "type": ref_type,
        "journal": journal,
        "volume": volume,
        "issue": issue,
        "pages": pages,
        "publisher": publisher,
        "doi": doi or None,
        "url": url or None,
        "pdf_path": pdf_path or None,
        "verified_online": bool(status.upper() in CITABLE_STATUSES and not pdf_path and (doi or url)),
        "verified_date": datetime.date.today().isoformat() if status.upper() in CITABLE_STATUSES else "",
        "status": status.upper(),
        "cited_in": [],
        "key_findings": key_findings,
    }
    refs.append(entry)
    save_registry(data, root)
    sync_all_reference_files(root)
    return entry


def main():
    parser = argparse.ArgumentParser(description="Single Source of Truth Referensi Skripsi")
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("sync", help="Sinkronkan registry YAML -> index.md, bibliography.bib, dan 07_DAFTAR_PUSTAKA.md")
    sub.add_parser("check", help="Validasi integritas file PDF dan status referensi")

    p_add = sub.add_parser("add", help="Tambahkan referensi baru ke registry")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--authors", required=True, help="Pisahkan banyak penulis dengan ';'")
    p_add.add_argument("--year", required=True)
    p_add.add_argument("--type", default="jurnal", choices=["jurnal", "buku", "prosiding", "laporan_resmi", "skripsi_tesis"])
    p_add.add_argument("--journal", default="")
    p_add.add_argument("--volume", default="")
    p_add.add_argument("--issue", default="")
    p_add.add_argument("--pages", default="")
    p_add.add_argument("--publisher", default="")
    p_add.add_argument("--doi", default="")
    p_add.add_argument("--url", default="")
    p_add.add_argument("--pdf", default="")
    p_add.add_argument("--status", default="DISCOVERED")
    p_add.add_argument("--notes", default="")

    args = parser.parse_args()

    if args.cmd == "add":
        entry = add_reference(
            title=args.title,
            authors=args.authors,
            year=args.year,
            ref_type=args.type,
            journal=args.journal,
            volume=args.volume,
            issue=args.issue,
            pages=args.pages,
            publisher=args.publisher,
            doi=args.doi,
            url=args.url,
            pdf_path=args.pdf,
            status=args.status,
            key_findings=args.notes,
        )
        print(f"[+] Referensi ditambahkan: {entry['id']} ({entry['cite_key']}) [{entry['status']}]")
        return 0

    if args.cmd == "check":
        res = validate_registry_integrity()
        print(f"[*] Total referensi terdaftar: {res['count']}")
        for w in res["warnings"]:
            print(f"    [!] Peringatan: {w}")
        for e in res["errors"]:
            print(f"    [-] Error: {e}")
        print(f"[{'+' if res['valid'] else '-'}] Integritas Katalog Pustaka: {'VALID' if res['valid'] else 'GAGAL'}")
        return 0 if res["valid"] else 1

    # Default: sync
    res = sync_all_reference_files()
    print(f"[+] Sinkronisasi pustaka selesai ({res['count']} referensi, valid={res['valid']}).")
    return 0 if res["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
