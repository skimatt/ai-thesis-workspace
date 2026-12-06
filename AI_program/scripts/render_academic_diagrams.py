"""
RENDER ACADEMIC DIAGRAMS MODULE - AUTO-SVG ENGINE
Universitas Almuslim - Fakultas Ilmu Komputer - Program Studi Informatika
Acuan Baku: SOP_DIAGRAM.md v4.0 & ASSETS/DIAGRAM/STANDARD_EXAMPLES/

Menghasilkan diagram monokromatik berbasis kode menjadi Vektor SVG Otomatis (.svg)
menggunakan React Flow + ELK.js / Dagre (.flow.json) dan Graphviz (.dot):
1. Use Case Diagram (ELK.js + Subsystem boundary «subsystem», stick-figure actors, use case ovals)
2. ERD Notasi Peter Chen (Graphviz neato/dot & ELK.js: entitas kotak, relasi diamond, atribut elips PK bergaris bawah, kardinalitas)
3. DFD Diagram Konteks / Level 0 (Graphviz & ELK.js: lingkaran proses pusat, entitas luar kapital, panah berlabel)
4. Flowchart Algoritma ANSI/ISO (ELK.js / Dagre orthogonal routing)
"""

import os
import json
from pathlib import Path
from render_diagram import render_to_svg, svg_to_png_300dpi


def _write_json(path_obj, data):
    path_obj.parent.mkdir(parents=True, exist_ok=True)
    path_obj.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_text(path_obj, content):
    path_obj.parent.mkdir(parents=True, exist_ok=True)
    path_obj.write_text(content, encoding="utf-8")


def render_use_case_diagram(output_svg_path, system_title, actors_left, actors_right, use_cases, connections, layout="elk", save_source=True, also_png=False):
    """
    Membangun spesifikasi React Flow + ELK.js/Dagre (.flow.json) dan merender Use Case Diagram -> .svg
    sesuai standar 01_contoh_use_case_diagram.png.
    """
    out_svg = Path(output_svg_path).resolve()
    src_json = out_svg.with_suffix(".flow.json")

    nodes = []
    edges = []

    for i, act in enumerate(actors_left):
        nodes.append({"id": f"act_l_{i}", "label": act, "shape": "actor"})

    uc_id_map = {}
    for i, uc in enumerate(use_cases):
        uid = f"uc_{i}"
        uc_id_map[uc] = uid
        nodes.append({"id": uid, "label": uc, "shape": "usecase", "group": "sys_boundary"})

    for i, act in enumerate(actors_right):
        nodes.append({"id": f"act_r_{i}", "label": act, "shape": "actor"})

    act_id_map = {}
    for i, act in enumerate(actors_left):
        act_id_map[act] = (f"act_l_{i}", "left")
    for i, act in enumerate(actors_right):
        act_id_map[act] = (f"act_r_{i}", "right")

    for idx, conn in enumerate(connections):
        act_name, uc_name = conn[0], conn[1]
        if act_name in act_id_map and uc_name in uc_id_map:
            aid, side = act_id_map[act_name]
            uid = uc_id_map[uc_name]
            # Arah kiri->kanan: aktor kiri -> usecase, usecase -> aktor kanan
            src_id, tgt_id = (aid, uid) if side == "left" else (uid, aid)
            edges.append({
                "id": f"e_{idx}",
                "source": src_id,
                "target": tgt_id,
                "style": "solid",
                "arrow": "none",
            })

    spec = {
        "title": f"Use Case Diagram - {system_title}",
        "diagramType": "usecase",
        "layout": layout,
        "direction": "LR",
        "nodeSpacing": 28,
        "layerSpacing": 95,
        "groups": [
            {
                "id": "sys_boundary",
                "label": f"«subsystem»\n{system_title}",
                "direction": "TB",
                "nodeSpacing": 20,
                "layerSpacing": 24,
            }
        ],
        "nodes": nodes,
        "edges": edges,
    }

    _write_json(src_json, spec)
    render_to_svg(src_json, out_svg, layout=layout)
    if also_png:
        svg_to_png_300dpi(out_svg, out_svg.with_suffix(".png"))
    if not save_source and src_json.exists():
        src_json.unlink()
    return out_svg.exists()


def render_chen_erd(output_svg_path, entities, relationships, attributes, gv_engine="dot", save_source=True, also_png=False):
    """
    Membangun sumber Graphviz (.dot) notasi Peter Chen dan merendernya otomatis ke .svg
    sesuai standar 02_simbol_erd_chen_notation.png & 03_contoh_erd_akademik.png.
    - entities: list[str] atau dict[str, any]
    - relationships: list of tuple (rel_name, ent1, ent2, card1, card2) atau legacy 6-tuple (rel_name, pos, ent1, ent2, card1, card2)
    - attributes: dict[ent_name, list of (attr_name, is_pk)] atau legacy (attr_name, pos, is_pk)
    """
    out_svg = Path(output_svg_path).resolve()
    src_dot = out_svg.with_suffix(".dot")

    ent_names = list(entities.keys()) if isinstance(entities, dict) else list(entities)

    lines = [
        "graph ChenERD {",
        '  graph [bgcolor="#FFFFFF", fontname="Times New Roman", pad="0.3", ranksep="0.55", nodesep="0.4", splines=true, overlap=false];',
        '  node [fontname="Times New Roman", fontsize=11, color="#000000", fillcolor="#FFFFFF", style="filled", penwidth=1.4];',
        '  edge [fontname="Times New Roman", fontsize=10, color="#000000", penwidth=1.2];',
        "",
        "  // Entitas (Kotak Persegi Panjang)",
    ]

    for ent in ent_names:
        eid = f"E_{ent}"
        lines.append(f'  "{eid}" [label="{ent}", shape=box, penwidth=1.6, margin="0.18,0.10"];')

    lines.append("")
    lines.append("  // Atribut (Elips, Primary Key bergaris bawah)")
    for ent, attr_list in attributes.items():
        eid = f"E_{ent}"
        for idx, item in enumerate(attr_list):
            if len(item) == 3:
                attr_name, _, is_pk = item
            else:
                attr_name, is_pk = item
            aid = f"A_{ent}_{idx}"
            if is_pk:
                lines.append(f'  "{aid}" [label=<<u><b>*{attr_name}</b></u>>, shape=ellipse, penwidth=1.6];')
            else:
                lines.append(f'  "{aid}" [label="{attr_name}", shape=ellipse, penwidth=1.1];')
            lines.append(f'  "{eid}" -- "{aid}";')

    lines.append("")
    lines.append("  // Relasi (Belah Ketupat / Diamond) & Kardinalitas")
    for idx, rel in enumerate(relationships):
        if len(rel) == 6:
            rel_name, _, ent1, ent2, card1, card2 = rel
        else:
            rel_name, ent1, ent2, card1, card2 = rel
        rid = f"R_{idx}"
        lines.append(f'  "{rid}" [label="{rel_name}", shape=diamond, penwidth=1.5, margin="0.12,0.08"];')
        lines.append(f'  "E_{ent1}" -- "{rid}" [label=" {card1} "];')
        lines.append(f'  "{rid}" -- "E_{ent2}" [label=" {card2} "];')

    lines.append("}")
    _write_text(src_dot, "\n".join(lines) + "\n")
    render_to_svg(src_dot, out_svg, gv_engine=gv_engine)
    if also_png:
        svg_to_png_300dpi(out_svg, out_svg.with_suffix(".png"))
    if not save_source and src_dot.exists():
        src_dot.unlink()
    return out_svg.exists()


def render_dfd_context(output_svg_path, system_title, entities_data, gv_engine="dot", save_source=True, also_png=False):
    """
    Membangun sumber Graphviz (.dot) untuk DFD Diagram Konteks (Level 0) dan merender otomatis ke .svg
    sesuai standar 04_contoh_dfd_level_0_konteks.png.
    - entities_data: list of (ent_name, flows) atau legacy (ent_name, pos_tuple, flows)
      dimana flows = list of ('in'|'out', label_text)
    """
    out_svg = Path(output_svg_path).resolve()
    src_dot = out_svg.with_suffix(".dot")

    title_escaped = system_title.replace("\n", "\\n")
    lines = [
        "digraph DFDKonteks {",
        '  graph [rankdir=LR, bgcolor="#FFFFFF", fontname="Times New Roman", pad="0.3", ranksep="1.2", nodesep="0.6", splines=true];',
        '  node [fontname="Times New Roman", fontsize=11, color="#000000", fillcolor="#FFFFFF", style="filled"];',
        '  edge [fontname="Times New Roman", fontsize=10, color="#000000", penwidth=1.2, arrowsize=0.8];',
        "",
        f'  PROSES [label="{title_escaped}", shape=circle, penwidth=2.0, width=1.8, fixedsize=false, margin="0.15,0.15"];',
        "",
    ]

    for idx, item in enumerate(entities_data):
        if len(item) == 3:
            ent_name, _, flows = item
        else:
            ent_name, flows = item
        eid = f"ENT_{idx}"
        lines.append(f'  {eid} [label="{ent_name.upper()}", shape=box, penwidth=1.6, margin="0.22,0.12"];')
        for direction, label_text in flows:
            lbl = label_text.replace('"', '\\"')
            if direction == "in":
                lines.append(f'  {eid} -> PROSES [label=" {lbl} "];')
            else:
                lines.append(f'  PROSES -> {eid} [label=" {lbl} "];')

    lines.append("}")
    _write_text(src_dot, "\n".join(lines) + "\n")
    render_to_svg(src_dot, out_svg, gv_engine=gv_engine)
    if also_png:
        svg_to_png_300dpi(out_svg, out_svg.with_suffix(".png"))
    if not save_source and src_dot.exists():
        src_dot.unlink()
    return out_svg.exists()


def render_flowchart(output_svg_path, nodes, edges, title="Flowchart Algoritma", layout="elk", direction="TB", save_source=True, also_png=False):
    """
    Membangun spesifikasi React Flow + ELK.js/Dagre (.flow.json) untuk Flowchart ANSI/ISO -> .svg.
    """
    out_svg = Path(output_svg_path).resolve()
    src_json = out_svg.with_suffix(".flow.json")

    spec = {
        "title": title,
        "diagramType": "flowchart",
        "layout": layout,
        "direction": direction,
        "nodeSpacing": 40,
        "layerSpacing": 52,
        "nodes": nodes,
        "edges": edges,
    }
    _write_json(src_json, spec)
    render_to_svg(src_json, out_svg, layout=layout)
    if also_png:
        svg_to_png_300dpi(out_svg, out_svg.with_suffix(".png"))
    if not save_source and src_json.exists():
        src_json.unlink()
    return out_svg.exists()


def render_dfd_level_1(
    output_svg_path,
    processes,
    external_entities,
    data_stores,
    flows,
    title="Data Flow Diagram (DFD) Level 1",
    layout="elk",
    direction="LR",
    save_source=True,
    also_png=False,
):
    """
    Menghasilkan DFD Level 1 (.flow.json -> .svg) dengan notasi standar:
    - processes: list of (id, label) mis. [("p1", "1.0\nKelola Kriteria"), ...]
    - external_entities: list of (id, label) mis. [("e1", "ADMIN"), ...]
    - data_stores: list of (id, store_code, label) mis. [("d1", "D1", "Data Kriteria"), ...]
    - flows: list of (source_id, target_id, label)
    """
    out_svg = Path(output_svg_path).resolve()
    src_json = out_svg.with_suffix(".flow.json")

    nodes = []
    for eid, elabel in external_entities:
        nodes.append({"id": eid, "label": str(elabel).upper(), "shape": "external_entity"})
    for pid, plabel in processes:
        nodes.append({"id": pid, "label": str(plabel), "shape": "dfd_process"})
    for item in data_stores:
        if len(item) == 3:
            did, dcode, dlabel = item
        else:
            did, dlabel = item[0], item[1]
            dcode = ""
        node_obj = {"id": did, "label": str(dlabel), "shape": "datastore"}
        if dcode:
            node_obj["storeCode"] = str(dcode)
        nodes.append(node_obj)

    edges = []
    for idx, fl in enumerate(flows):
        src_id, tgt_id, flabel = fl[0], fl[1], fl[2]
        edges.append({
            "id": f"f_{idx}",
            "source": src_id,
            "target": tgt_id,
            "label": str(flabel),
            "style": "solid",
            "arrow": "normal",
        })

    spec = {
        "title": title,
        "diagramType": "dfd",
        "layout": layout,
        "direction": direction,
        "nodeSpacing": 42,
        "layerSpacing": 95,
        "nodes": nodes,
        "edges": edges,
    }
    _write_json(src_json, spec)
    render_to_svg(src_json, out_svg, layout=layout)
    if also_png:
        svg_to_png_300dpi(out_svg, out_svg.with_suffix(".png"))
    if not save_source and src_json.exists():
        src_json.unlink()
    return out_svg.exists()


def render_activity_swimlane(
    output_svg_path,
    actor_name,
    system_name,
    actor_steps,
    system_steps,
    transitions,
    gv_engine="dot",
    save_source=True,
    also_png=False,
):
    """
    Menghasilkan Activity Diagram 2 Swimlane (Aktor vs Sistem) berbasis Graphviz (.dot -> .svg).
    - actor_steps: list of (id, label[, shape]) shape: 'start'|'action'|'decision'|'end'
    - system_steps: list of (id, label[, shape])
    - transitions: list of (src_id, tgt_id[, label])
    """
    out_svg = Path(output_svg_path).resolve()
    src_dot = out_svg.with_suffix(".dot")

    def _step_attr(item):
        sid = item[0]
        lbl = str(item[1]).replace('"', '\\"')
        shp = item[2] if len(item) > 2 else "action"
        if shp == "start":
            return f'    "{sid}" [label="", shape=circle, width=0.26, height=0.26, fixedsize=true, fillcolor="#000000"];'
        if shp == "end":
            return f'    "{sid}" [label="", shape=doublecircle, width=0.26, height=0.26, fixedsize=true, fillcolor="#000000"];'
        if shp == "decision":
            return f'    "{sid}" [label="{lbl}", shape=diamond, penwidth=1.4, margin="0.12,0.06"];'
        return f'    "{sid}" [label="{lbl}", shape=box, style="rounded,filled", penwidth=1.4, margin="0.18,0.10"];'

    lines = [
        "digraph ActivitySwimlane {",
        '  graph [rankdir=TB, bgcolor="#FFFFFF", fontname="Times New Roman", pad="0.3", ranksep="0.5", nodesep="0.45", splines=polyline, compound=true];',
        '  node [fontname="Times New Roman", fontsize=11, color="#000000", fillcolor="#FFFFFF", style="filled"];',
        '  edge [fontname="Times New Roman", fontsize=10, color="#000000", penwidth=1.2, arrowsize=0.8];',
        "",
        "  subgraph cluster_actor {",
        f'    label="{actor_name}";',
        '    fontname="Times New Roman"; fontsize=12; style="solid"; color="#000000"; penwidth=1.5;',
    ]
    for st in actor_steps:
        lines.append(_step_attr(st))
    lines.extend([
        "  }",
        "",
        "  subgraph cluster_system {",
        f'    label="{system_name}";',
        '    fontname="Times New Roman"; fontsize=12; style="solid"; color="#000000"; penwidth=1.5;',
    ])
    for st in system_steps:
        lines.append(_step_attr(st))
    lines.extend(["  }", ""])

    for tr in transitions:
        src_id, tgt_id = tr[0], tr[1]
        lbl = tr[2] if len(tr) > 2 else ""
        if lbl:
            lbl_esc = str(lbl).replace('"', '\\"')
            lines.append(f'  "{src_id}" -> "{tgt_id}" [label=" {lbl_esc} "];')
        else:
            lines.append(f'  "{src_id}" -> "{tgt_id}";')

    lines.append("}")
    _write_text(src_dot, "\n".join(lines) + "\n")
    render_to_svg(src_dot, out_svg, gv_engine=gv_engine)
    if also_png:
        svg_to_png_300dpi(out_svg, out_svg.with_suffix(".png"))
    if not save_source and src_dot.exists():
        src_dot.unlink()
    return out_svg.exists()


def render_system_architecture(
    output_svg_path,
    tiers,
    connections,
    title="Arsitektur Sistem",
    layout="elk",
    direction="TB",
    save_source=True,
    also_png=False,
):
    """
    Menghasilkan Diagram Arsitektur Sistem Berlapis (.flow.json -> .svg) menggunakan ELK.js groups.
    - tiers: list of dict {"id": "tier1", "label": "Presentation Layer", "nodes": [{"id": "ui", "label": "Antarmuka Web", "shape": "process"}]}
    - connections: list of (src_id, tgt_id[, label])
    """
    out_svg = Path(output_svg_path).resolve()
    src_json = out_svg.with_suffix(".flow.json")

    groups = []
    nodes = []
    for t in tiers:
        gid = t["id"]
        groups.append({
            "id": gid,
            "label": t["label"],
            "direction": "LR",
            "nodeSpacing": 28,
            "layerSpacing": 36,
        })
        for n in t.get("nodes", []):
            nodes.append({
                "id": n["id"],
                "label": n["label"],
                "shape": n.get("shape", "process"),
                "group": gid,
            })

    edges = []
    for idx, conn in enumerate(connections):
        src_id, tgt_id = conn[0], conn[1]
        lbl = conn[2] if len(conn) > 2 else ""
        edge_obj = {"id": f"arch_{idx}", "source": src_id, "target": tgt_id, "style": "solid", "arrow": "normal"}
        if lbl:
            edge_obj["label"] = str(lbl)
        edges.append(edge_obj)

    spec = {
        "title": title,
        "diagramType": "architecture",
        "layout": layout,
        "direction": direction,
        "nodeSpacing": 35,
        "layerSpacing": 70,
        "groups": groups,
        "nodes": nodes,
        "edges": edges,
    }
    _write_json(src_json, spec)
    render_to_svg(src_json, out_svg, layout=layout)
    if also_png:
        svg_to_png_300dpi(out_svg, out_svg.with_suffix(".png"))
    if not save_source and src_json.exists():
        src_json.unlink()
    return out_svg.exists()


if __name__ == "__main__":
    test_dir = Path("ASSETS/DIAGRAM/GENERATED_TESTS").resolve()
    test_dir.mkdir(parents=True, exist_ok=True)

    # 1. Test Generate Use Case (React Flow + ELK.js -> SVG)
    render_use_case_diagram(
        test_dir / "test_use_case.svg",
        "Sistem ATM Bank",
        ["Nasabah", "Teknisi ATM"],
        ["Pihak Bank"],
        ["Cek Saldo", "Setor Tunai", "Tarik Tunai", "Transfer Dana", "Perawatan Sistem", "Perbaikan Teknis"],
        [
            ("Nasabah", "Cek Saldo"),
            ("Nasabah", "Setor Tunai"),
            ("Nasabah", "Tarik Tunai"),
            ("Nasabah", "Transfer Dana"),
            ("Teknisi ATM", "Perawatan Sistem"),
            ("Teknisi ATM", "Perbaikan Teknis"),
            ("Pihak Bank", "Cek Saldo"),
            ("Pihak Bank", "Transfer Dana"),
        ],
        layout="elk",
    )

    # 2. Test Generate Chen ERD (Graphviz -> SVG)
    render_chen_erd(
        test_dir / "test_chen_erd.svg",
        entities=["mahasiswa", "dosen", "mata_kuliah", "ruang"],
        relationships=[
            ("membimbing", "dosen", "mahasiswa", "1", "N"),
            ("mengambil", "mahasiswa", "mata_kuliah", "M", "N"),
            ("mengajar", "dosen", "mata_kuliah", "1", "N"),
            ("digunakan", "ruang", "mata_kuliah", "1", "1"),
        ],
        attributes={
            "mahasiswa": [("nim", True), ("nama_mhs", False), ("alamat", False)],
            "dosen": [("nip", True), ("nama_dosen", False)],
            "mata_kuliah": [("kode_mk", True), ("nama_mk", False)],
            "ruang": [("kode_ruang", True), ("kapasitas", False)],
        },
    )

    # 3. Test Generate DFD Konteks (Graphviz -> SVG)
    render_dfd_context(
        test_dir / "test_dfd_konteks.svg",
        "SI Penjualan\nMapleway Healthy\n& Snack",
        [
            ("MANAJER", [("in", "Data Produk"), ("in", "Data Admin")]),
            ("MARKETING", [("out", "Info Konfirmasi"), ("in", "Data Komentar")]),
            ("PEMBELI", [("in", "Data Pembelian"), ("out", "Validasi Pendaftaran")]),
        ],
    )

    # 4. Test Generate Flowchart Algoritma (React Flow + Dagre -> SVG)
    render_flowchart(
        test_dir / "test_flowchart_dagre.svg",
        title="Flowchart Metode Weighted Product (WP)",
        layout="dagre",
        direction="TB",
        nodes=[
            {"id": "start", "label": "Mulai", "shape": "terminator"},
            {"id": "in", "label": "Input Data Kriteria, Bobot, & Alternatif", "shape": "io"},
            {"id": "norm", "label": "Perbaikan Bobot (Normalisasi Sigma W = 1)", "shape": "process"},
            {"id": "vec_s", "label": "Hitung Vektor S (Perkalian Pangkat Bobot)", "shape": "process"},
            {"id": "vec_v", "label": "Hitung Vektor V (Nilai Relatif Preferensi)", "shape": "process"},
            {"id": "check", "label": "Data Valid?", "shape": "decision"},
            {"id": "rank", "label": "Urutkan Peringkat Tertinggi ke Terendah", "shape": "process"},
            {"id": "out", "label": "Tampilkan Laporan Rekomendasi", "shape": "io"},
            {"id": "end", "label": "Selesai", "shape": "terminator"},
        ],
        edges=[
            {"source": "start", "target": "in"},
            {"source": "in", "target": "check"},
            {"source": "check", "target": "in", "label": "Tidak"},
            {"source": "check", "target": "norm", "label": "Ya"},
            {"source": "norm", "target": "vec_s"},
            {"source": "vec_s", "target": "vec_v"},
            {"source": "vec_v", "target": "rank"},
            {"source": "rank", "target": "out"},
            {"source": "out", "target": "end"},
        ],
    )
