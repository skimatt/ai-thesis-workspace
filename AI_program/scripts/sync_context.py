"""
SYNC CONTEXT MODULE - SINGLE SOURCE OF TRUTH (CONTEXT_SKRIPSI.txt <-> config/thesis.yaml)
Universitas Almuslim - Fakultas Ilmu Komputer - Program Studi Informatika

Menjamin sinkronisasi dua arah antara parameter penelitian di CONTEXT_SKRIPSI.txt
dan konfigurasi deklaratif config/thesis.yaml agar tidak terjadi split-brain metadata.
"""

import argparse
import re
import sys
from pathlib import Path
import yaml

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]

INLINE_FIELDS = [
    ("Nama Mahasiswa", "author"),
    ("NIM / NPM", "student_id"),
    ("Program Studi", "study_program"),
    ("Fakultas", "faculty"),
    ("Perguruan Tinggi", "institution"),
    ("Tahun Akademik", "academic_year"),
    ("Dosen Pembimbing I", "supervisor_1"),
    ("NIDN Pembimbing I", "nidn_supervisor_1"),
    ("Dosen Pembimbing II", "supervisor_2"),
    ("NIDN Pembimbing II", "nidn_supervisor_2"),
    ("Judul Skripsi", "title"),
    ("- Nama Instansi/Perusahaan", "research_object"),
    ("- Alamat Lengkap", "research_location"),
]

NEXTLINE_FIELDS = [
    ("Bidang Keahlian / Peminatan:", "field_of_study"),
    ("Metode Komputasi / Algoritma Inti:", "core_algorithm"),
]

DEFAULT_PLACEHOLDERS = {
    "author": "[NAMA MAHASISWA]",
    "student_id": "[NIM / NPM]",
    "study_program": "Informatika",
    "faculty": "Fakultas Ilmu Komputer (FIKOM)",
    "institution": "Universitas Almuslim",
    "academic_year": "2025/2026",
    "supervisor_1": "[NAMA DOSEN PEMBIMBING I, GELAR]",
    "nidn_supervisor_1": "[NIDN PEMBIMBING I]",
    "supervisor_2": "[NAMA DOSEN PEMBIMBING II, GELAR]",
    "nidn_supervisor_2": "[NIDN PEMBIMBING II]",
    "title": "[JUDUL PENELITIAN SKRIPSI INFORMATIKA]",
    "field_of_study": "[BIDANG PEMINATAN / KEAHLIAN: SPK / RPL / AI / JARINGAN]",
    "research_object": "[NAMA INSTANSI / PERUSAHAAN OBJEK RISET]",
    "research_location": "[ALAMAT LENGKAP OBJEK RISET]",
    "core_algorithm": "[METODE KOMPUTASI / ALGORITMA INTI]",
}


def is_placeholder(val):
    """Mendeteksi apakah nilai masih berupa placeholder template atau kosong."""
    if val is None:
        return True
    s = str(val).strip()
    if not s:
        return True
    if s.startswith("[NEEDS USER INPUT]"):
        return True
    if s.startswith("[") and s.endswith("]"):
        return True
    return False


def _clean_context_value(raw_val):
    """Membersihkan catatan contoh di belakang nilai placeholder jika masih template."""
    s = raw_val.strip()
    if s.startswith("[NEEDS USER INPUT]"):
        return "[NEEDS USER INPUT]"
    return s


def parse_context_skripsi(context_path):
    """Membaca field metadata utama dari berkas CONTEXT_SKRIPSI.txt."""
    p = Path(context_path)
    if not p.exists():
        return {}

    lines = p.read_text(encoding="utf-8").splitlines()
    parsed = {}

    for i, line in enumerate(lines):
        stripped = line.strip()
        for label, key in INLINE_FIELDS:
            pat = rf"^{re.escape(label)}\s*:\s*(.*)$"
            m = re.match(pat, stripped)
            if m:
                parsed[key] = _clean_context_value(m.group(1))
                break

        for header, key in NEXTLINE_FIELDS:
            if stripped == header and i + 1 < len(lines):
                parsed[key] = _clean_context_value(lines[i + 1])
                break

    return parsed


def _update_context_file(context_path, updates):
    """Memperbarui nilai field tertentu di CONTEXT_SKRIPSI.txt tanpa merusak format dokumen."""
    p = Path(context_path)
    if not p.exists() or not updates:
        return False

    lines = p.read_text(encoding="utf-8").splitlines()
    changed = False

    for i, line in enumerate(lines):
        stripped = line.strip()
        replaced = False
        for label, key in INLINE_FIELDS:
            if key in updates:
                pat = rf"^({re.escape(label)}\s*:\s*)(.*)$"
                m = re.match(pat, stripped)
                if m:
                    new_line = f"{m.group(1)}{updates[key]}"
                    if lines[i] != new_line:
                        lines[i] = new_line
                        changed = True
                    replaced = True
                    break
        if replaced:
            continue

        for header, key in NEXTLINE_FIELDS:
            if key in updates and stripped == header and i + 1 < len(lines):
                if lines[i + 1] != str(updates[key]):
                    lines[i + 1] = str(updates[key])
                    changed = True
                break

    if changed:
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return changed


def _extract_year(academic_year_val, fallback="2026"):
    """Mengekstrak 4 digit tahun akhir dari string Tahun Akademik (mis. 2025/2026 -> 2026)."""
    matches = re.findall(r"(20\d{2})", str(academic_year_val))
    if matches:
        return matches[-1]
    return fallback


def sync_context_and_yaml(root_dir=None):
    """
    Menjalankan sinkronisasi dua arah CONTEXT_SKRIPSI.txt <-> config/thesis.yaml.
    Prioritas: nilai nyata (non-placeholder) dari CONTEXT_SKRIPSI.txt menyalin ke thesis.yaml,
    sedangkan nilai nyata di thesis.yaml mengisi field CONTEXT_SKRIPSI.txt yang masih placeholder.
    """
    root = Path(root_dir) if root_dir else WORKSPACE_ROOT
    context_path = root / "CONTEXT_SKRIPSI.txt"
    yaml_path = root / "config" / "thesis.yaml"

    ctx_data = parse_context_skripsi(context_path)
    yaml_raw = {}
    if yaml_path.exists():
        yaml_raw = yaml.safe_load(yaml_path.read_text(encoding="utf-8")) or {}

    thesis = yaml_raw.setdefault("thesis", {})
    yaml_changed = False
    ctx_updates = {}

    all_keys = [k for _, k in INLINE_FIELDS] + [k for _, k in NEXTLINE_FIELDS]
    for key in all_keys:
        c_val = ctx_data.get(key)
        y_val = thesis.get(key)

        c_empty = is_placeholder(c_val)
        y_empty = is_placeholder(y_val)

        # Kasus khusus Program Studi (CONTEXT: "Informatika (S1)", YAML: "Informatika")
        if key == "study_program" and not c_empty and not y_empty:
            continue

        if not c_empty and (y_empty or str(c_val).strip() != str(y_val).strip()):
            thesis[key] = str(c_val).strip()
            yaml_changed = True
            if key == "academic_year":
                thesis["year"] = _extract_year(c_val, thesis.get("year", "2026"))
        elif c_empty and not y_empty:
            # Jangan timpa default academic_year di CONTEXT_SKRIPSI jika YAML masih default template
            if key == "academic_year" and str(y_val).strip() == "2025/2026":
                continue
            ctx_updates[key] = str(y_val).strip()

    # Pastikan konfigurasi workflow hybrid selalu tercatat di thesis.yaml
    if thesis.get("workflow_mode") != "hybrid_live_word":
        thesis["workflow_mode"] = "hybrid_live_word"
        yaml_changed = True
    if not thesis.get("active_docx"):
        thesis["active_docx"] = "workspace/skripsi_aktif.docx"
        yaml_changed = True

    ctx_changed = _update_context_file(context_path, ctx_updates)

    if yaml_changed and yaml_path.parent.exists():
        yaml_path.write_text(yaml.dump(yaml_raw, allow_unicode=True, sort_keys=False), encoding="utf-8")

    # Susun ringkasan status kelengkapan
    missing_fields = []
    for key in all_keys:
        val = thesis.get(key)
        if is_placeholder(val):
            missing_fields.append(key)

    return {
        "yaml_changed": yaml_changed,
        "context_changed": ctx_changed,
        "thesis": thesis,
        "missing_fields": missing_fields,
        "ready": len(missing_fields) == 0,
    }


def main():
    parser = argparse.ArgumentParser(description="Sinkronisasi CONTEXT_SKRIPSI.txt dan config/thesis.yaml")
    parser.add_argument("--status", action="store_true", help="Tampilkan status pengisian parameter tanpa mengubah file")
    parser.add_argument("--sync", action="store_true", help="Sinkronkan dua arah CONTEXT_SKRIPSI.txt <-> config/thesis.yaml")
    parser.add_argument("--root", default=str(WORKSPACE_ROOT), help="Root workspace proyek")
    args = parser.parse_args()

    if args.status and not args.sync:
        root = Path(args.root)
        ctx = parse_context_skripsi(root / "CONTEXT_SKRIPSI.txt")
        y_path = root / "config" / "thesis.yaml"
        y_data = (yaml.safe_load(y_path.read_text(encoding="utf-8")) or {}).get("thesis", {}) if y_path.exists() else {}
        all_keys = [k for _, k in INLINE_FIELDS] + [k for _, k in NEXTLINE_FIELDS]
        print("=== STATUS METADATA PENELITIAN (SINGLE SOURCE OF TRUTH) ===")
        filled = 0
        for k in all_keys:
            cv = ctx.get(k, "")
            yv = y_data.get(k, "")
            state = "TERISI" if (not is_placeholder(cv) or not is_placeholder(yv)) else "KOSONG ([NEEDS USER INPUT])"
            if state == "TERISI":
                filled += 1
            print(f" - {k:20s}: {state}")
        print(f"Total terisi: {filled}/{len(all_keys)}")
        return 0

    res = sync_context_and_yaml(args.root)
    print(f"[+] Sinkronisasi selesai (yaml_changed={res['yaml_changed']}, context_changed={res['context_changed']})")
    if res["missing_fields"]:
        print(f"[!] Parameter belum diisi mahasiswa ({len(res['missing_fields'])}): {', '.join(res['missing_fields'])}")
    else:
        print("[+] Seluruh parameter metadata penelitian sudah lengkap!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
