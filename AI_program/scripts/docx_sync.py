"""
DOCX SYNC MODULE - NON-DESTRUCTIVE LIVE WORD DIFF, COMMENTS, TRACK CHANGES & PULL SYNC
Universitas Almuslim - Fakultas Ilmu Komputer - Program Studi Informatika

Menjamin agent selalu menyadari perubahan manual pengguna maupun catatan revisi dosen di Word:
1. Safe Open-File Reader: Membaca file .docx aktif tanpa error walau sedang dibuka di MS Word.
2. Comment Inspector: Mengekstrak komentar Word (penulis, tanggal, kutipan teks, subbab, isi pesan).
3. Track Changes Inspector: Mengekstrak revisi <w:ins> dan <w:del> beserta author & timestamp.
4. Structural Snapshot & Diff: Membandingkan .docx aktif vs snapshot terakhir per BAB/Subbab/Tabel.
5. Reverse Sync (pull): Menarik perubahan manual dari .docx kembali ke drafts/*.md secara aman.
"""

import argparse
import datetime
import difflib
import json
import os
import re
import shutil
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import docx

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ACTIVE_DOCX = "workspace/skripsi_aktif.docx"
SNAPSHOT_DIR_REL = "AI_program/working/.snapshots"
SHADOW_TEMP_REL = "AI_program/temp/_shadow_read.docx"
MAX_HISTORY_SNAPSHOTS = 10

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W_PREFIX = f"{{{W_NS}}}"


def _resolve_root(root_dir=None):
    return Path(root_dir).resolve() if root_dir else WORKSPACE_ROOT


def _resolve_path(path_like, root):
    p = Path(path_like)
    return p if p.is_absolute() else (root / p)


def open_docx_safely(docx_path, root_dir=None):
    """
    Menyalin .docx ke temp shadow buffer via stream biner sehingga aman dibaca
    meskipun file sedang dibuka di Microsoft Word Windows.
    Mengembalikan Path menuju salinan shadow.
    """
    root = _resolve_root(root_dir)
    src = _resolve_path(docx_path, root)
    if not src.exists():
        raise FileNotFoundError(f"Berkas Word tidak ditemukan: {src}")

    shadow = root / SHADOW_TEMP_REL
    shadow.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(src, "rb") as fsrc, open(shadow, "wb") as fdst:
            shutil.copyfileobj(fsrc, fdst)
    except PermissionError:
        # Fallback salin via copy command jika handle Windows agak ketat
        shutil.copy(src, shadow)
    return shadow


def _paragraph_text_from_xml(p_elem):
    """Mengambil seluruh teks normal (w:t) dari elemen w:p."""
    texts = []
    for elem in p_elem.iter():
        if elem.tag == f"{W_PREFIX}t" and elem.text:
            texts.append(elem.text)
        elif elem.tag == f"{W_PREFIX}tab":
            texts.append("\t")
    return "".join(texts).strip()


def _detect_heading_style(p_elem):
    """Mendeteksi apakah paragraf XML adalah Heading 1/2/3 atau heading BAB."""
    pPr = p_elem.find(f"{W_PREFIX}pPr")
    style_val = ""
    if pPr is not None:
        pStyle = pPr.find(f"{W_PREFIX}pStyle")
        if pStyle is not None:
            style_val = pStyle.attrib.get(f"{W_PREFIX}val", "") or pStyle.attrib.get("val", "")
    txt = _paragraph_text_from_xml(p_elem)
    low_style = style_val.lower().replace(" ", "")
    if low_style in {"heading1", "judul1"} or re.match(r"^BAB\s+[IVXLCDM]+\b", txt):
        return "H1"
    if low_style in {"heading2", "judul2"} or re.match(r"^\d+\.\d+\s+", txt):
        return "H2"
    if low_style in {"heading3", "judul3"} or re.match(r"^\d+\.\d+\.\d+\s+", txt):
        return "H3"
    return "P"


def extract_word_comments(docx_path, root_dir=None):
    """
    Mengekstrak seluruh komentar dari word/comments.xml dan memetakan posisi subbab
    serta teks yang disorot dari word/document.xml.
    """
    shadow = open_docx_safely(docx_path, root_dir=root_dir)
    comments_meta = {}
    anchors = {}

    with zipfile.ZipFile(shadow, "r") as zf:
        if "word/comments.xml" not in zf.namelist():
            return []

        c_root = ET.fromstring(zf.read("word/comments.xml"))
        for c in c_root.findall(f"{W_PREFIX}comment"):
            cid = c.attrib.get(f"{W_PREFIX}id", "")
            author = c.attrib.get(f"{W_PREFIX}author", "Unknown")
            date = c.attrib.get(f"{W_PREFIX}date", "")
            c_texts = [t.text for t in c.iter(f"{W_PREFIX}t") if t.text]
            comments_meta[cid] = {
                "id": cid,
                "author": author,
                "date": date,
                "comment_text": " ".join(c_texts).strip(),
            }

        if "word/document.xml" in zf.namelist():
            d_root = ET.fromstring(zf.read("word/document.xml"))
            body = d_root.find(f"{W_PREFIX}body")
            current_section = "BAGIAN AWAL"
            active_ranges = {}

            if body is not None:
                for child in body:
                    if child.tag != f"{W_PREFIX}p":
                        continue
                    p_txt = _paragraph_text_from_xml(child)
                    htype = _detect_heading_style(child)
                    if htype in {"H1", "H2", "H3"} and p_txt:
                        current_section = p_txt

                    # Kumpulkan teks di antara commentRangeStart & commentRangeEnd
                    for elem in child.iter():
                        if elem.tag == f"{W_PREFIX}commentRangeStart":
                            cid = elem.attrib.get(f"{W_PREFIX}id", "")
                            active_ranges[cid] = {"section": current_section, "quoted": [], "para": p_txt}
                        elif elem.tag == f"{W_PREFIX}t" and elem.text:
                            for cid in active_ranges:
                                active_ranges[cid]["quoted"].append(elem.text)
                        elif elem.tag == f"{W_PREFIX}commentRangeEnd":
                            cid = elem.attrib.get(f"{W_PREFIX}id", "")
                            if cid in active_ranges:
                                info = active_ranges.pop(cid)
                                anchors[cid] = {
                                    "section": info["section"],
                                    "quoted_text": "".join(info["quoted"]).strip(),
                                    "paragraph_preview": info["para"][:140],
                                }
                        elif elem.tag == f"{W_PREFIX}commentReference":
                            cid = elem.attrib.get(f"{W_PREFIX}id", "")
                            if cid not in anchors:
                                anchors[cid] = {
                                    "section": current_section,
                                    "quoted_text": "",
                                    "paragraph_preview": p_txt[:140],
                                }

    results = []
    for cid, meta in comments_meta.items():
        anc = anchors.get(cid, {"section": "-", "quoted_text": "", "paragraph_preview": ""})
        results.append({
            "id": cid,
            "author": meta["author"],
            "date": meta["date"],
            "section": anc["section"],
            "quoted_text": anc["quoted_text"],
            "comment_text": meta["comment_text"],
            "paragraph_preview": anc["paragraph_preview"],
        })
    return results


def extract_tracked_changes(docx_path, root_dir=None):
    """Mengekstrak revisi Track Changes (<w:ins> dan <w:del>) dari word/document.xml."""
    shadow = open_docx_safely(docx_path, root_dir=root_dir)
    revisions = []

    with zipfile.ZipFile(shadow, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            return []
        d_root = ET.fromstring(zf.read("word/document.xml"))
        body = d_root.find(f"{W_PREFIX}body")
        if body is None:
            return []

        current_section = "BAGIAN AWAL"
        for child in body:
            if child.tag != f"{W_PREFIX}p":
                continue
            p_txt = _paragraph_text_from_xml(child)
            htype = _detect_heading_style(child)
            if htype in {"H1", "H2", "H3"} and p_txt:
                current_section = p_txt

            for ins in child.iter(f"{W_PREFIX}ins"):
                ins_txt = "".join(t.text for t in ins.iter(f"{W_PREFIX}t") if t.text).strip()
                if ins_txt:
                    revisions.append({
                        "type": "INSERTION",
                        "author": ins.attrib.get(f"{W_PREFIX}author", "Unknown"),
                        "date": ins.attrib.get(f"{W_PREFIX}date", ""),
                        "section": current_section,
                        "text": ins_txt,
                        "paragraph_preview": p_txt[:140],
                    })

            for dele in child.iter(f"{W_PREFIX}del"):
                del_txt = "".join(t.text for t in dele.iter(f"{W_PREFIX}delText") if t.text).strip()
                if del_txt:
                    revisions.append({
                        "type": "DELETION",
                        "author": dele.attrib.get(f"{W_PREFIX}author", "Unknown"),
                        "date": dele.attrib.get(f"{W_PREFIX}date", ""),
                        "section": current_section,
                        "text": del_txt,
                        "paragraph_preview": p_txt[:140],
                    })
    return revisions


def _extract_structural_blocks(docx_path, root_dir=None):
    """
    Mengekstrak urutan blok struktur (H1/H2/H3/P/TBL) dari dokumen Word
    untuk perbandingan diff yang akurat per bagian.
    """
    shadow = open_docx_safely(docx_path, root_dir=root_dir)
    doc = docx.Document(str(shadow))
    blocks = []
    current_section = "BAGIAN AWAL"

    for child in doc.element.body:
        tag = child.tag.split("}")[-1]
        if tag == "p":
            txt = _paragraph_text_from_xml(child)
            if not txt:
                continue
            btype = _detect_heading_style(child)
            if btype in {"H1", "H2", "H3"}:
                current_section = txt
            blocks.append({
                "type": btype,
                "section": current_section,
                "text": txt,
            })
        elif tag == "tbl":
            rows_repr = []
            for tr in child.findall(f"{W_PREFIX}tr"):
                cells_repr = []
                for tc in tr.findall(f"{W_PREFIX}tc"):
                    cell_txt = " ".join(_paragraph_text_from_xml(p) for p in tc.findall(f"{W_PREFIX}p")).strip()
                    cells_repr.append(cell_txt)
                rows_repr.append(" | ".join(cells_repr))
            tbl_txt = "\n".join(rows_repr).strip()
            if tbl_txt:
                blocks.append({
                    "type": "TBL",
                    "section": current_section,
                    "text": tbl_txt,
                })
    return blocks


def snapshot_docx(docx_path=DEFAULT_ACTIVE_DOCX, root_dir=None):
    """Menyimpan snapshot baseline Word ke AI_program/working/.snapshots/."""
    root = _resolve_root(root_dir)
    shadow = open_docx_safely(docx_path, root_dir=root)
    snap_dir = root / SNAPSHOT_DIR_REL
    snap_dir.mkdir(parents=True, exist_ok=True)

    latest = snap_dir / "latest_snapshot.docx"
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    archived = snap_dir / f"snap_{stamp}.docx"

    shutil.copy2(shadow, latest)
    shutil.copy2(shadow, archived)

    # Bersihkan riwayat snapshot lama (maks simpan MAX_HISTORY_SNAPSHOTS)
    snaps = sorted(snap_dir.glob("snap_*.docx"))
    if len(snaps) > MAX_HISTORY_SNAPSHOTS:
        for old in snaps[: len(snaps) - MAX_HISTORY_SNAPSHOTS]:
            try:
                old.unlink()
            except Exception:
                pass

    return str(latest)


def diff_against_snapshot(docx_path=DEFAULT_ACTIVE_DOCX, snapshot_path=None, root_dir=None, save_reports=True):
    """
    Membandingkan dokumen Word aktif dengan snapshot terakhir dan memeriksa komentar serta Track Changes.
    """
    root = _resolve_root(root_dir)
    target = _resolve_path(docx_path, root)
    snap = _resolve_path(snapshot_path, root) if snapshot_path else (root / SNAPSHOT_DIR_REL / "latest_snapshot.docx")

    if not target.exists():
        return {
            "status": "NO_TARGET",
            "has_changes": False,
            "changes": [],
            "comments": [],
            "tracked_changes": [],
            "summary": f"Berkas target tidak ditemukan: {target}",
        }

    comments = extract_word_comments(target, root_dir=root)
    tracked = extract_tracked_changes(target, root_dir=root)

    if not snap.exists():
        report = {
            "status": "NO_SNAPSHOT",
            "has_changes": bool(comments or tracked),
            "changes": [],
            "comments": comments,
            "tracked_changes": tracked,
            "summary": "Belum ada snapshot baseline. Jalankan snapshot_docx() terlebih dahulu.",
        }
        if save_reports:
            _save_diff_reports(report, root)
        return report

    old_blocks = _extract_structural_blocks(snap, root_dir=root)
    new_blocks = _extract_structural_blocks(target, root_dir=root)

    old_sigs = [f"[{b['type']}] {b['text']}" for b in old_blocks]
    new_sigs = [f"[{b['type']}] {b['text']}" for b in new_blocks]

    sm = difflib.SequenceMatcher(None, old_sigs, new_sigs)
    changes = []

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        elif tag == "replace":
            # Pasangkan 1:1 sebanyak mungkin sebagai MODIFIED, sisanya ADDED/REMOVED
            pair_n = min(i2 - i1, j2 - j1)
            for k in range(pair_n):
                ob = old_blocks[i1 + k]
                nb = new_blocks[j1 + k]
                changes.append({
                    "change_type": "MODIFIED",
                    "section": nb["section"],
                    "block_type": nb["type"],
                    "old_text": ob["text"],
                    "new_text": nb["text"],
                })
            for k in range(pair_n, i2 - i1):
                ob = old_blocks[i1 + k]
                changes.append({
                    "change_type": "REMOVED",
                    "section": ob["section"],
                    "block_type": ob["type"],
                    "old_text": ob["text"],
                    "new_text": "",
                })
            for k in range(pair_n, j2 - j1):
                nb = new_blocks[j1 + k]
                changes.append({
                    "change_type": "ADDED",
                    "section": nb["section"],
                    "block_type": nb["type"],
                    "old_text": "",
                    "new_text": nb["text"],
                })
        elif tag == "delete":
            for k in range(i1, i2):
                ob = old_blocks[k]
                changes.append({
                    "change_type": "REMOVED",
                    "section": ob["section"],
                    "block_type": ob["type"],
                    "old_text": ob["text"],
                    "new_text": "",
                })
        elif tag == "insert":
            for k in range(j1, j2):
                nb = new_blocks[k]
                changes.append({
                    "change_type": "ADDED",
                    "section": nb["section"],
                    "block_type": nb["type"],
                    "old_text": "",
                    "new_text": nb["text"],
                })

    has_changes = bool(changes or comments or tracked)
    status = "MODIFIED" if has_changes else "CLEAN"
    summary = (
        f"Status={status} | Perubahan Blok={len(changes)} | "
        f"Komentar Word={len(comments)} | Track Changes={len(tracked)}"
    )

    report = {
        "status": status,
        "has_changes": has_changes,
        "changes": changes,
        "comments": comments,
        "tracked_changes": tracked,
        "summary": summary,
    }
    if save_reports:
        _save_diff_reports(report, root)
    return report


def _save_diff_reports(report, root):
    rep_dir = root / "workspace" / "reports"
    rep_dir.mkdir(parents=True, exist_ok=True)
    (rep_dir / "word_diff_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    md_lines = [
        "# LAPORAN DETEKSI PERUBAHAN DOKUMEN WORD AKTIF",
        "",
        f"**Ringkasan:** {report['summary']}",
        "",
    ]
    if report["comments"]:
        md_lines.append("## 1. Komentar Word (Catatan Dosen / Penulis)")
        for c in report["comments"]:
            md_lines.append(f"- **[{c['id']}] {c['author']}** ({c['section']}): \"{c['comment_text']}\" — Teks disorot: `{c['quoted_text']}`")
        md_lines.append("")

    if report["tracked_changes"]:
        md_lines.append("## 2. Track Changes Aktif (<w:ins> / <w:del>)")
        for tc in report["tracked_changes"]:
            md_lines.append(f"- **{tc['type']}** oleh *{tc['author']}* ({tc['section']}): `{tc['text']}`")
        md_lines.append("")

    if report["changes"]:
        md_lines.append("## 3. Perubahan Konten Manual vs Snapshot Terakhir")
        for idx, ch in enumerate(report["changes"], start=1):
            md_lines.append(f"### {idx}. [{ch['change_type']}] {ch['section']} ({ch['block_type']})")
            if ch["old_text"]:
                md_lines.append(f"- **Sebelumnya:** {ch['old_text'][:280]}")
            if ch["new_text"]:
                md_lines.append(f"- **Saat Ini:** {ch['new_text'][:280]}")
            md_lines.append("")
    elif not report["comments"] and not report["tracked_changes"]:
        md_lines.append("Tidak ada perubahan manual, komentar, maupun Track Changes sejak snapshot terakhir.")

    (rep_dir / "word_diff_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")


def _runs_to_markdown(paragraph):
    """Mengonversi runs python-docx menjadi teks Markdown dengan **bold** dan *italic*."""
    parts = []
    for r in paragraph.runs:
        t = r.text
        if not t:
            continue
        if r.bold and r.italic:
            parts.append(f"***{t}***")
        elif r.bold:
            parts.append(f"**{t}**")
        elif r.italic:
            parts.append(f"*{t}*")
        else:
            parts.append(t)
    raw = "".join(parts).strip()
    return raw if raw else paragraph.text.strip()


def _collect_existing_image_map(root):
    """Memetakan 'Gambar X.X' -> path gambar yang sudah tercatat di drafts/*.md."""
    img_map = {}
    drafts_dir = root / "drafts"
    if not drafts_dir.exists():
        return img_map
    for md in drafts_dir.glob("*.md"):
        content = md.read_text(encoding="utf-8")
        for cap, path in re.findall(r"!\[(.*?)\]\((.*?)\)", content):
            m = re.match(r"^(Gambar\s+\d+\.\d+)", cap.strip(), flags=re.IGNORECASE)
            if m:
                img_map[m.group(1).lower()] = path.strip()
    return img_map


def pull_docx_to_drafts(docx_path=DEFAULT_ACTIVE_DOCX, root_dir=None):
    """
    Menarik perubahan isi dari dokumen Word aktif kembali ke berkas drafts/*.md
    (BAB I s.d. BAB VI, DAFTAR PUSTAKA, DAFTAR RIWAYAT HIDUP) setelah membuat backup drafts/.
    """
    root = _resolve_root(root_dir)
    shadow = open_docx_safely(docx_path, root_dir=root)
    doc = docx.Document(str(shadow))
    drafts_dir = root / "drafts"
    drafts_dir.mkdir(parents=True, exist_ok=True)

    # 1. Backup drafts sebelum overwrite
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = root / SNAPSHOT_DIR_REL / "drafts_backup" / f"backup_{stamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    for md in drafts_dir.glob("*.md"):
        shutil.copy2(md, backup_dir / md.name)

    img_map = _collect_existing_image_map(root)

    roman_to_file = {
        "I": "01_BAB_I.md",
        "II": "02_BAB_II.md",
        "III": "03_BAB_III.md",
        "IV": "04_BAB_IV.md",
        "V": "05_BAB_V.md",
        "VI": "06_BAB_VI.md",
    }

    sections_md = {}
    current_file = None
    pending_bab_line = False

    for child in doc.element.body:
        tag = child.tag.split("}")[-1]
        if tag == "p":
            p = docx.text.paragraph.Paragraph(child, doc)
            raw_text = p.text.strip()
            if not raw_text:
                continue

            style_name = (p.style.name if p.style else "").lower()

            # Deteksi mulai BAB
            m_bab = re.match(r"^BAB\s+([IVXLCDM]+)\b(.*)$", raw_text)
            if m_bab and ("heading" in style_name or raw_text.startswith("BAB ")):
                rom = m_bab.group(1)
                rest = m_bab.group(2).strip()
                if rom in roman_to_file:
                    current_file = roman_to_file[rom]
                    sections_md.setdefault(current_file, [])
                    sections_md[current_file].append(f"# BAB {rom}")
                    if rest:
                        sections_md[current_file].append(f"# {rest}")
                        pending_bab_line = False
                    else:
                        pending_bab_line = True
                continue

            if pending_bab_line and current_file and ("heading" in style_name or raw_text.isupper()):
                sections_md[current_file].append(f"# {raw_text}")
                pending_bab_line = False
                continue
            pending_bab_line = False

            if raw_text == "DAFTAR PUSTAKA" and "heading" in style_name:
                current_file = "07_DAFTAR_PUSTAKA.md"
                sections_md.setdefault(current_file, ["# DAFTAR PUSTAKA"])
                continue

            if raw_text == "DAFTAR RIWAYAT HIDUP" and "heading" in style_name:
                current_file = "08_DAFTAR_RIWAYAT_HIDUP.md"
                sections_md.setdefault(current_file, ["# DAFTAR RIWAYAT HIDUP"])
                continue

            if current_file is None:
                continue

            # Subbab
            if "heading 2" in style_name or re.match(r"^\d+\.\d+\s+", raw_text):
                sections_md[current_file].append(f"\n## {raw_text}")
                continue
            if "heading 3" in style_name or re.match(r"^\d+\.\d+\.\d+\s+", raw_text):
                sections_md[current_file].append(f"\n### {raw_text}")
                continue

            # Caption Tabel
            if re.match(r"^Tabel\s+\d+\.\d+\s+", raw_text):
                tbl_cap = re.sub(r"\s+", " ", raw_text)
                sections_md[current_file].append(f"\n### {tbl_cap}")
                continue

            # Caption Gambar -> rekonstuksi markdown image link
            m_cap = re.match(r"^(Gambar\s+\d+\.\d+)\s+(.*)", raw_text)
            if m_cap:
                gkey = m_cap.group(1).lower()
                gpath = img_map.get(gkey, f"ASSETS/DIAGRAM/{gkey.replace(' ', '_').replace('.', '_')}.svg")
                clean_cap = f"{m_cap.group(1)} {m_cap.group(2).strip()}"
                sections_md[current_file].append(f"\n![{clean_cap}]({gpath})")
                continue

            # List alfanumerik bertingkat (jika ada tab setelah prefix)
            md_line = _runs_to_markdown(p)
            m_list = re.match(r"^\*{0,2}(\d+\.|[a-zA-Z]\.|\d+\)|[a-zA-Z]\)|\(\d+\)|\([a-zA-Z]\))\*{0,2}\t+(.*)", md_line)
            if m_list:
                sections_md[current_file].append(f"{m_list.group(1)} {m_list.group(2).strip()}")
                continue

            sections_md[current_file].append(f"\n{md_line}")

        elif tag == "tbl" and current_file:
            tbl = docx.table.Table(child, doc)
            if not tbl.rows:
                continue
            md_rows = []
            for r_idx, row in enumerate(tbl.rows):
                vals = [c.text.strip().replace("\n", " ") for c in row.cells]
                md_rows.append("| " + " | ".join(vals) + " |")
                if r_idx == 0:
                    md_rows.append("| " + " | ".join(["---"] * len(vals)) + " |")
            sections_md[current_file].append("\n" + "\n".join(md_rows))

    updated_files = []
    for fname, lines in sections_md.items():
        target_md = drafts_dir / fname
        target_md.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
        updated_files.append(fname)

    # Perbarui snapshot setelah pull berhasil
    snapshot_docx(docx_path, root_dir=root)
    return {"updated_files": updated_files, "backup_dir": str(backup_dir)}


def main():
    parser = argparse.ArgumentParser(description="Non-Destructive Word Sync & Diff Inspector")
    parser.add_argument("action", choices=["status", "diff", "snapshot", "pull"], help="Aksi sinkronisasi")
    parser.add_argument("docx_path", nargs="?", default=DEFAULT_ACTIVE_DOCX, help="Path file .docx target")
    args = parser.parse_args()

    if args.action == "snapshot":
        snap = snapshot_docx(args.docx_path)
        print(f"[+] Snapshot baseline Word berhasil disimpan: {snap}")
        return 0

    if args.action == "pull":
        res = pull_docx_to_drafts(args.docx_path)
        print(f"[+] Reverse sync Word -> Markdown selesai ({len(res['updated_files'])} berkas diperbarui).")
        print(f"    Backup drafts lama: {res['backup_dir']}")
        return 0

    report = diff_against_snapshot(args.docx_path, save_reports=(args.action == "diff"))
    print(f"[*] {report['summary']}")
    if args.action == "diff":
        if report["comments"]:
            print("\n--- Komentar Word ---")
            for c in report["comments"]:
                print(f"  [{c['id']}] {c['author']} ({c['section']}): {c['comment_text']}")
        if report["tracked_changes"]:
            print("\n--- Track Changes ---")
            for tc in report["tracked_changes"]:
                print(f"  [{tc['type']}] {tc['author']} ({tc['section']}): {tc['text']}")
        if report["changes"]:
            print("\n--- Perubahan Blok vs Snapshot ---")
            for ch in report["changes"][:15]:
                print(f"  [{ch['change_type']}] {ch['section']} ({ch['block_type']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
