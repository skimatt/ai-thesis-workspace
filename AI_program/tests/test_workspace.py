"""
UNIT & INTEGRATION TEST SUITE - WORKSPACE SKRIPSI INFORMATIKA ENGINE (v4.0)
Memvalidasi seluruh modul Python inti, Auto-SVG, Grafik, Word Diff Sync,
Sinkronisasi Metadata & Referensi, Workspace Skills, QA Gate v3.0, dan Hard Release Gate.
"""

import glob
import json
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
import docx
import yaml

sys.path.insert(0, os.path.abspath("AI_program/scripts"))


class TestWorkspaceEngine(unittest.TestCase):

    def test_agents_md_size_and_no_stale_paths(self):
        """AGENTS.md wajib < 24,000 bytes (tidak terpotong Antigravity) dan bebas path lama."""
        agents_path = Path("AGENTS.md")
        self.assertTrue(agents_path.exists())
        size_bytes = agents_path.stat().st_size
        self.assertLess(size_bytes, 24000, f"AGENTS.md terlalu besar ({size_bytes} bytes >= 24000)!")
        content = agents_path.read_text(encoding="utf-8")
        self.assertNotIn("PEDOMAN_PENULISAN_SKRIPSI_INFORMATIKA", content)

    def test_workspace_skills_frontmatter(self):
        """Memastikan kelima Workspace Skills di .agents/skills/ ada dan memiliki frontmatter valid."""
        expected_skills = [
            "skripsi-word-live",
            "skripsi-riset-pustaka",
            "skripsi-diagram-tabel",
            "skripsi-penulisan-bab",
            "skripsi-qa-finalisasi",
        ]
        for sname in expected_skills:
            spath = Path(".agents/skills") / sname / "SKILL.md"
            self.assertTrue(spath.exists(), f"Skill {spath} tidak ditemukan!")
            txt = spath.read_text(encoding="utf-8")
            self.assertTrue(txt.startswith("---\n"), f"{spath} wajib diawali YAML frontmatter!")
            parts = txt.split("---", 2)
            self.assertGreaterEqual(len(parts), 3)
            meta = yaml.safe_load(parts[1])
            self.assertEqual(meta.get("name"), sname)
            self.assertTrue(bool(meta.get("description")))

    def test_template_exists_and_valid(self):
        """Memastikan master template Word ada dan memiliki konfigurasi baku."""
        template_path = os.path.abspath("AI_program/working/template_skripsi_almuslim.docx")
        self.assertTrue(os.path.exists(template_path), "Template Word master tidak ditemukan!")
        doc = docx.Document(template_path)
        self.assertGreaterEqual(len(doc.sections), 5, "Jumlah section Word kurang dari 5!")

        sec0 = doc.sections[0]
        self.assertEqual(round(sec0.top_margin.cm, 1), 4.0)
        self.assertEqual(round(sec0.left_margin.cm, 1), 4.0)
        self.assertEqual(round(sec0.right_margin.cm, 1), 3.0)
        self.assertEqual(round(sec0.bottom_margin.cm, 1), 3.0)
        self.assertEqual(doc.styles["Normal"].paragraph_format.line_spacing, 1.5)

    def test_document_yaml_line_spacing_is_1_5(self):
        """Memastikan config/document.yaml menetapkan spasi paragraf 1.5."""
        with open("config/document.yaml", "r", encoding="utf-8") as f:
            conf = yaml.safe_load(f)
        self.assertEqual(conf["document"]["line_spacing"], 1.5)

    def test_sync_context_bidirectional(self):
        """Menguji sinkronisasi dua arah CONTEXT_SKRIPSI.txt <-> config/thesis.yaml."""
        from sync_context import sync_context_and_yaml

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config").mkdir()
            shutil.copy2("CONTEXT_SKRIPSI.txt", root / "CONTEXT_SKRIPSI.txt")
            shutil.copy2("config/thesis.yaml", root / "config" / "thesis.yaml")

            # Isi Nama & Judul di CONTEXT_SKRIPSI.txt
            ctx_txt = (root / "CONTEXT_SKRIPSI.txt").read_text(encoding="utf-8")
            ctx_txt = ctx_txt.replace("Nama Mahasiswa      : [NEEDS USER INPUT]", "Nama Mahasiswa      : Budi Santoso")
            ctx_txt = ctx_txt.replace("Judul Skripsi       : [NEEDS USER INPUT]", "Judul Skripsi       : SISTEM PENDUKUNG KEPUTUSAN UJI")
            (root / "CONTEXT_SKRIPSI.txt").write_text(ctx_txt, encoding="utf-8")

            # Isi Metode di thesis.yaml
            y_data = yaml.safe_load((root / "config" / "thesis.yaml").read_text(encoding="utf-8"))
            y_data["thesis"]["core_algorithm"] = "Weighted Product (WP)"
            (root / "config" / "thesis.yaml").write_text(yaml.dump(y_data, allow_unicode=True), encoding="utf-8")

            res = sync_context_and_yaml(root)
            self.assertEqual(res["thesis"]["author"], "Budi Santoso")
            self.assertEqual(res["thesis"]["title"], "SISTEM PENDUKUNG KEPUTUSAN UJI")

            updated_ctx = (root / "CONTEXT_SKRIPSI.txt").read_text(encoding="utf-8")
            self.assertIn("Weighted Product (WP)", updated_ctx)

    def test_sync_references_single_source_of_truth(self):
        """Menguji sync_references.py hanya memasukkan sumber VERIFIED ke 07_DAFTAR_PUSTAKA.md."""
        from sync_references import add_reference, validate_registry_integrity

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "REFERENSI" / "pdf" / "jurnal").mkdir(parents=True)
            (root / "drafts").mkdir()
            (root / "REFERENSI" / "reference_registry.yaml").write_text("references: []\n", encoding="utf-8")

            # Sumber 1: DISCOVERED (belum boleh masuk Daftar Pustaka)
            add_reference(
                title="Artikel Belum Verifikasi",
                authors="Andi Pratama",
                year=2023,
                ref_type="jurnal",
                status="DISCOVERED",
                root_dir=root,
            )
            # Sumber 2: VERIFIED dengan PDF fisik nyata
            dummy_pdf = root / "REFERENSI" / "pdf" / "jurnal" / "REF-002_sari_2024.pdf"
            dummy_pdf.write_bytes(b"%PDF-1.4 test")
            add_reference(
                title="Penerapan Weighted Product pada Seleksi",
                authors="Dewi Sari",
                year=2024,
                ref_type="jurnal",
                journal="Jurnal Informatika",
                volume="6",
                issue="1",
                pages="1-10",
                pdf_path="REFERENSI/pdf/jurnal/REF-002_sari_2024.pdf",
                status="VERIFIED",
                root_dir=root,
            )

            chk = validate_registry_integrity(root)
            self.assertTrue(chk["valid"], f"Integrity check gagal: {chk['errors']}")
            dp_text = (root / "drafts" / "07_DAFTAR_PUSTAKA.md").read_text(encoding="utf-8")
            self.assertIn("Sari, D. 2024", dp_text)
            self.assertNotIn("Pratama", dp_text)

    def test_docx_sync_diff_comments_revisions_and_pull(self):
        """Menguji docx_sync.py mendeteksi perubahan paragraf, komentar XML, Track Changes, dan pull -> MD."""
        from docx_sync import snapshot_docx, diff_against_snapshot, pull_docx_to_drafts

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "workspace" / "reports").mkdir(parents=True)
            (root / "drafts").mkdir()
            (root / "AI_program" / "temp").mkdir(parents=True)
            (root / "AI_program" / "working" / ".snapshots").mkdir(parents=True)

            active_docx = root / "workspace" / "skripsi_aktif.docx"
            d = docx.Document()
            d.add_paragraph("BAB I", style="Heading 1")
            d.add_paragraph("PENDAHULUAN", style="Heading 1")
            d.add_paragraph("1.1 Latar Belakang Masalah", style="Heading 2")
            d.add_paragraph("Paragraf awal sebelum diedit mahasiswa.")
            d.save(str(active_docx))

            snapshot_docx(active_docx, root_dir=root)
            clean_diff = diff_against_snapshot(active_docx, root_dir=root)
            self.assertEqual(clean_diff["status"], "CLEAN")

            # Modifikasi paragraf dan sisipkan <w:ins> serta word/comments.xml
            d2 = docx.Document(str(active_docx))
            d2.paragraphs[-1].text = "Paragraf awal sudah diedit manual oleh mahasiswa."
            d2.add_paragraph("Paragraf tambahan baru setelah bimbingan.")
            d2.save(str(active_docx))

            # Suntikkan <w:ins> dan word/comments.xml ke dalam arsip zip .docx
            injected = root / "injected.docx"
            with zipfile.ZipFile(active_docx, "r") as zin, zipfile.ZipFile(injected, "w") as zout:
                for item in zin.infolist():
                    data = zin.read(item.filename)
                    if item.filename == "word/document.xml":
                        xml_str = data.decode("utf-8")
                        xml_str = xml_str.replace(
                            "</w:body>",
                            '<w:p><w:commentRangeStart w:id="0"/><w:ins w:id="1" w:author="Dosen" w:date="2026-12-06T10:00:00Z"><w:r><w:t>Tambahan revisi dosen</w:t></w:r></w:ins><w:commentRangeEnd w:id="0"/><w:r><w:commentReference w:id="0"/></w:r></w:p></w:body>',
                        )
                        data = xml_str.encode("utf-8")
                    zout.writestr(item, data)
                zout.writestr(
                    "word/comments.xml",
                    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    '<w:comments xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                    '<w:comment w:id="0" w:author="Pembimbing I" w:date="2026-12-06T10:05:00Z">'
                    '<w:p><w:r><w:t>Perjelas data observasi pada BAB I.</w:t></w:r></w:p>'
                    "</w:comment></w:comments>",
                )
            shutil.copy2(injected, active_docx)

            mod_diff = diff_against_snapshot(active_docx, root_dir=root)
            self.assertEqual(mod_diff["status"], "MODIFIED")
            self.assertGreaterEqual(len(mod_diff["changes"]), 1)
            self.assertEqual(len(mod_diff["comments"]), 1)
            self.assertEqual(mod_diff["comments"][0]["author"], "Pembimbing I")
            self.assertEqual(len(mod_diff["tracked_changes"]), 1)
            self.assertEqual(mod_diff["tracked_changes"][0]["type"], "INSERTION")

            pull_res = pull_docx_to_drafts(active_docx, root_dir=root)
            self.assertIn("01_BAB_I.md", pull_res["updated_files"])
            bab1_txt = (root / "drafts" / "01_BAB_I.md").read_text(encoding="utf-8")
            self.assertIn("Paragraf awal sudah diedit manual oleh mahasiswa.", bab1_txt)

    def test_auto_svg_diagram_engines_and_charts(self):
        """Menguji seluruh generator diagram SVG (termasuk DFD Level 1, Swimlane, Arsitektur) dan grafik."""
        from render_academic_diagrams import (
            render_use_case_diagram,
            render_chen_erd,
            render_flowchart,
            render_dfd_level_1,
            render_activity_swimlane,
            render_system_architecture,
        )
        from render_charts import render_ranking_bar_chart, render_confusion_matrix_plot
        from build_skripsi import add_smart_image

        tmp_dir = os.path.abspath("AI_program/temp/test_svg_unit")
        os.makedirs(tmp_dir, exist_ok=True)

        uc_svg = os.path.join(tmp_dir, "unit_uc.svg")
        erd_svg = os.path.join(tmp_dir, "unit_erd.svg")
        fc_svg = os.path.join(tmp_dir, "unit_fc.svg")
        dfd1_svg = os.path.join(tmp_dir, "unit_dfd1.svg")
        swim_svg = os.path.join(tmp_dir, "unit_swim.svg")
        arch_svg = os.path.join(tmp_dir, "unit_arch.svg")
        chart_png = os.path.join(tmp_dir, "unit_chart.png")
        cm_png = os.path.join(tmp_dir, "unit_cm.png")

        self.assertTrue(render_use_case_diagram(
            uc_svg, "Sistem Uji", ["Admin"], ["Pimpinan"],
            ["Login", "Kelola Data"], [("Admin", "Login"), ("Admin", "Kelola Data"), ("Pimpinan", "Login")],
            layout="elk"
        ))
        self.assertTrue(render_chen_erd(
            erd_svg, ["user", "log"], [("mencatat", "user", "log", "1", "N")],
            {"user": [("id_user", True)], "log": [("id_log", True)]}
        ))
        self.assertTrue(render_flowchart(
            fc_svg,
            [{"id": "a", "label": "Mulai", "shape": "terminator"}, {"id": "b", "label": "Selesai", "shape": "terminator"}],
            [{"source": "a", "target": "b"}],
            layout="dagre"
        ))
        self.assertTrue(render_dfd_level_1(
            dfd1_svg,
            processes=[("p1", "1.0\nProses Data")],
            external_entities=[("e1", "ADMIN")],
            data_stores=[("d1", "D1", "Data Master")],
            flows=[("e1", "p1", "Input"), ("p1", "d1", "Simpan")],
        ))
        self.assertTrue(render_activity_swimlane(
            swim_svg,
            actor_name="Admin",
            system_name="Sistem SPK",
            actor_steps=[("s0", "", "start"), ("s1", "Input Data", "action")],
            system_steps=[("s2", "Hitung Bobot", "action"), ("s3", "", "end")],
            transitions=[("s0", "s1"), ("s1", "s2"), ("s2", "s3")],
        ))
        self.assertTrue(render_system_architecture(
            arch_svg,
            tiers=[
                {"id": "t1", "label": "Presentation Tier", "nodes": [{"id": "ui", "label": "Web Browser"}]},
                {"id": "t2", "label": "Data Tier", "nodes": [{"id": "db", "label": "MySQL", "shape": "database"}]},
            ],
            connections=[("ui", "db", "Query")],
        ))

        for svg_file in (uc_svg, erd_svg, fc_svg, dfd1_svg, swim_svg, arch_svg):
            self.assertTrue(os.path.exists(svg_file))
            with open(svg_file, "r", encoding="utf-8") as f:
                self.assertIn("<svg", f.read())

        render_ranking_bar_chart(chart_png, ["Alt A", "Alt B", "Alt C"], [0.42, 0.35, 0.23])
        render_confusion_matrix_plot(cm_png, [[18, 2], [1, 19]], ["Layak", "Tidak Layak"])
        self.assertTrue(os.path.exists(chart_png))
        self.assertTrue(os.path.exists(cm_png))

        test_doc = docx.Document()
        add_smart_image(test_doc, uc_svg, "Gambar 3.1 Uji Use Case SVG")
        self.assertGreaterEqual(len(test_doc.inline_shapes), 1)

    def test_draft_files_exist(self):
        """Memastikan seluruh berkas draf BAB I s.d. BAB VI tersedia di drafts/."""
        expected_files = [
            "drafts/00_BAGIAN_AWAL.md",
            "drafts/01_BAB_I.md",
            "drafts/02_BAB_II.md",
            "drafts/03_BAB_III.md",
            "drafts/04_BAB_IV.md",
            "drafts/05_BAB_V.md",
            "drafts/06_BAB_VI.md",
            "drafts/07_DAFTAR_PUSTAKA.md",
            "drafts/08_DAFTAR_RIWAYAT_HIDUP.md",
        ]
        for ef in expected_files:
            self.assertTrue(os.path.exists(ef), f"Berkas draf {ef} tidak ditemukan!")

    def test_table_styler_module(self):
        """Menguji pembuatan tabel tiga garis akademik Almuslim dengan total lebar <= 14.0 cm."""
        from table_styler import style_academic_table, get_optimal_column_widths
        doc = docx.Document()
        tbl = doc.add_table(rows=3, cols=8)
        widths = get_optimal_column_widths(tbl)
        self.assertAlmostEqual(sum(w.cm for w in widths), 14.0, places=1)
        style_academic_table(tbl)
        self.assertEqual(len(tbl.rows), 3)
        self.assertEqual(len(tbl.columns), 8)

    def test_compiler_output_preview(self):
        """Menguji kompilasi draf menjadi file Word preview."""
        from build_skripsi import build_full_thesis
        preview_path = os.path.abspath("AI_program/temp/test_preview.docx")
        success = build_full_thesis(preview_path)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(preview_path))
        doc = docx.Document(preview_path)
        self.assertGreater(len(doc.paragraphs), 50)
        if os.path.exists(preview_path):
            os.remove(preview_path)

    def test_qa_audit_v3_and_release_gate(self):
        """Menguji deteksi placeholder template, sitasi naratif + larangan IEEE, progress.json, & release_final."""
        from qa_audit import (
            calculate_word_and_page_count,
            check_placeholders,
            check_ieee_citations,
            extract_citations,
        )
        from release_final import release_final_thesis

        drafts = sorted(glob.glob("drafts/*.md"))
        words, pages, _ = calculate_word_and_page_count(drafts)
        self.assertGreater(words, 0)
        self.assertGreater(pages, 0)

        # Workspace template harus terdeteksi memiliki placeholder (tidak lagi false-clean!)
        placeholders = check_placeholders(drafts)
        self.assertGreater(len(placeholders), 0)

        # Uji deteksi sitasi naratif & larangan IEEE pada file temp
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "02_BAB_II.md"
            p.write_text("Menurut Turban (2007) dan hasil uji [1], sistem bekerja baik.", encoding="utf-8")
            cits = extract_citations([str(p)])
            self.assertIn(("Turban", "2007"), cits)
            ieee = check_ieee_citations([str(p)])
            self.assertEqual(len(ieee), 1)

        # Hard Release Gate harus menolak ekspor jika template belum lolos QA
        ok, msg, exported = release_final_thesis()
        self.assertFalse(ok)
        self.assertEqual(exported, [])
        self.assertIn("DITOLAK", msg)

        # Pastikan progress.json ikut terbarui
        prog = json.loads(Path("AI_program/logs/progress.json").read_text(encoding="utf-8"))
        self.assertEqual(prog["status_summary"]["total_word_count"], words)

    def test_open_source_repo_standards(self):
        """Memastikan kelengkapan berkas open-source (LICENSE, CITATION.cff, CI, manifests) & privasi path."""
        required_files = [
            "LICENSE",
            "CITATION.cff",
            "requirements.txt",
            "pyproject.toml",
            "CHANGELOG.md",
            "CONTRIBUTING.md",
            "CODE_OF_CONDUCT.md",
            "SECURITY.md",
            ".gitattributes",
            ".github/workflows/ci.yml",
            ".github/ISSUE_TEMPLATE/bug_report.yml",
            ".github/ISSUE_TEMPLATE/feature_request.yml",
            ".github/PULL_REQUEST_TEMPLATE.md",
        ]
        for rf in required_files:
            self.assertTrue(Path(rf).exists(), f"Berkas standar repo {rf} tidak ditemukan!")

        self.assertIn("MIT License", Path("LICENSE").read_text(encoding="utf-8"))

        cff = yaml.safe_load(Path("CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(cff.get("cff-version"), "1.2.0")
        self.assertEqual(cff.get("license"), "MIT")

        ci_yml = yaml.safe_load(Path(".github/workflows/ci.yml").read_text(encoding="utf-8"))
        self.assertIn("jobs", ci_yml)

        mcp_guide = Path("MCP_TOOLKIT_GUIDE.md").read_text(encoding="utf-8")
        self.assertNotIn("HP643", mcp_guide)


if __name__ == "__main__":
    unittest.main()
