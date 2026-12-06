#!/usr/bin/env node
/**
 * AUTO-SVG ACADEMIC DIAGRAM ENGINE
 * Universitas Almuslim - Fakultas Ilmu Komputer - Program Studi Informatika
 *
 * Mendukung 3 Engine Standar Industri -> Ekspor SVG Monokrom Otomatis:
 * 1. ELK.js / Dagre + React Flow Schema (.flow.json / .diagram.json) -> .svg (+ opsional HTML React Flow)
 * 2. Graphviz (.dot / .gv) -> .svg (Native `dot` CLI atau @viz-js/viz WASM offline)
 * 3. D2 (.d2) -> .svg (via `d2` CLI dengan layout ELK/Dagre)
 *
 * Standar Visual (SOP_DIAGRAM.md v4.0):
 * - Monokrom murni: latar #FFFFFF, garis & teks #000000, tanpa bayangan/gradasi.
 * - Tipografi: Times New Roman, serif.
 * - Output utama: Vektor SVG murni presisi siap cetak & konversi otomatis ke Word.
 */

import fs from "node:fs";
import path from "node:path";
import { execFileSync, spawnSync } from "node:child_process";
import ELK from "elkjs";
import dagre from "@dagrejs/dagre";
import { instance as vizInstance } from "@viz-js/viz";

const FONT_FAMILY = "'Times New Roman', Times, serif";

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

function escapeXml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

function wrapText(text, maxCharsPerLine = 22) {
  const rawLines = String(text ?? "").split(/\r?\n|\\n/);
  const lines = [];
  for (const raw of rawLines) {
    const words = raw.trim().split(/\s+/).filter(Boolean);
    if (words.length === 0) continue;
    let current = words[0];
    for (let i = 1; i < words.length; i++) {
      if ((current + " " + words[i]).length <= maxCharsPerLine) {
        current += " " + words[i];
      } else {
        lines.push(current);
        current = words[i];
      }
    }
    lines.push(current);
  }
  return lines.length > 0 ? lines : [""];
}

function defaultNodeDimensions(node) {
  const shape = node.shape || "process";
  const lines = wrapText(node.label || node.id, shape === "decision" || shape === "relationship" ? 16 : 22);
  const maxLen = Math.max(...lines.map((l) => l.length), 6);
  const textW = maxLen * 7.4;
  const textH = lines.length * 16;

  switch (shape) {
    case "actor":
      return { width: Math.max(84, textW + 16), height: 78 + (lines.length - 1) * 15 };
    case "dfd_process": {
      const diam = Math.max(115, Math.min(185, Math.max(textW + 34, textH + 46)));
      return { width: diam, height: diam };
    }
    case "decision":
    case "relationship":
    case "weak_relationship":
      return {
        width: Math.max(130, textW + 54),
        height: Math.max(66, textH + 38),
      };
    case "usecase":
      return {
        width: Math.max(155, textW + 46),
        height: Math.max(50, textH + 26),
      };
    case "attribute":
    case "pk_attribute":
    case "multivalue_attribute":
    case "derived_attribute":
      return {
        width: Math.max(110, textW + 34),
        height: Math.max(40, textH + 20),
      };
    case "terminator":
      return {
        width: Math.max(120, textW + 40),
        height: Math.max(42, textH + 20),
      };
    case "io":
      return {
        width: Math.max(150, textW + 52),
        height: Math.max(46, textH + 22),
      };
    case "datastore":
      return {
        width: Math.max(145, textW + 36),
        height: Math.max(42, textH + 18),
      };
    case "database":
      return {
        width: Math.max(120, textW + 36),
        height: Math.max(64, textH + 32),
      };
    case "entity":
    case "weak_entity":
    case "external_entity":
    case "process":
    case "box":
    default:
      return {
        width: Math.max(135, textW + 32),
        height: Math.max(46, textH + 22),
      };
  }
}

function commandExists(cmd) {
  try {
    const checker = process.platform === "win32" ? "where" : "which";
    const res = spawnSync(checker, [cmd], { stdio: "ignore" });
    return res.status === 0;
  } catch {
    return false;
  }
}

// ============================================================================
// SVG SHAPE RENDERERS (MONOCHROME ACADEMIC)
// ============================================================================

function renderMultilineText(lines, cx, cy, opts = {}) {
  const {
    fontSize = 12,
    fontWeight = "normal",
    textDecoration = "none",
    anchor = "middle",
    lineHeight = 15,
  } = opts;

  const startY = cy - ((lines.length - 1) * lineHeight) / 2;
  const decoAttr = textDecoration !== "none" ? ` text-decoration="${textDecoration}"` : "";
  const tspans = lines
    .map(
      (line, idx) =>
        `<tspan x="${cx.toFixed(1)}" y="${(startY + idx * lineHeight).toFixed(1)}"${decoAttr}>${escapeXml(line)}</tspan>`
    )
    .join("");
  return `<text text-anchor="${anchor}" dominant-baseline="central" font-family="${FONT_FAMILY}" font-size="${fontSize}" font-weight="${fontWeight}" fill="#000000">${tspans}</text>`;
}

function renderNodeSvg(node) {
  const { x, y, width: w, height: h } = node;
  const cx = x + w / 2;
  const cy = y + h / 2;
  const shape = node.shape || "process";
  const lines = wrapText(node.label || node.id, shape === "decision" || shape === "relationship" ? 16 : 22);
  const parts = [`<g class="node node-${escapeXml(shape)}" data-id="${escapeXml(node.id)}">`];

  switch (shape) {
    case "actor": {
      const headR = 10;
      const headY = y + 14;
      const neckY = headY + headR;
      const hipY = neckY + 20;
      const armY = neckY + 8;
      const footY = hipY + 18;
      parts.push(`<circle cx="${cx.toFixed(1)}" cy="${headY.toFixed(1)}" r="${headR}" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>`);
      parts.push(`<line x1="${cx.toFixed(1)}" y1="${neckY.toFixed(1)}" x2="${cx.toFixed(1)}" y2="${hipY.toFixed(1)}" stroke="#000000" stroke-width="1.6"/>`);
      parts.push(`<line x1="${(cx - 16).toFixed(1)}" y1="${armY.toFixed(1)}" x2="${(cx + 16).toFixed(1)}" y2="${armY.toFixed(1)}" stroke="#000000" stroke-width="1.6"/>`);
      parts.push(`<line x1="${cx.toFixed(1)}" y1="${hipY.toFixed(1)}" x2="${(cx - 13).toFixed(1)}" y2="${footY.toFixed(1)}" stroke="#000000" stroke-width="1.6"/>`);
      parts.push(`<line x1="${cx.toFixed(1)}" y1="${hipY.toFixed(1)}" x2="${(cx + 13).toFixed(1)}" y2="${footY.toFixed(1)}" stroke="#000000" stroke-width="1.6"/>`);
      parts.push(renderMultilineText(lines, cx, footY + 13, { fontSize: 11.5, fontWeight: "bold", lineHeight: 14 }));
      break;
    }

    case "usecase": {
      parts.push(`<ellipse cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" rx="${(w / 2).toFixed(1)}" ry="${(h / 2).toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.5"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11.5 }));
      break;
    }

    case "dfd_process": {
      const r = Math.min(w, h) / 2;
      parts.push(`<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${r.toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.8"/>`);
      if (node.processNo) {
        const lineY = cy - r + 24;
        const dx = Math.sqrt(Math.max(0, r * r - (r - 24) * (r - 24)));
        parts.push(`<line x1="${(cx - dx).toFixed(1)}" y1="${lineY.toFixed(1)}" x2="${(cx + dx).toFixed(1)}" y2="${lineY.toFixed(1)}" stroke="#000000" stroke-width="1.2"/>`);
        parts.push(renderMultilineText([node.processNo], cx, cy - r + 13, { fontSize: 10.5, fontWeight: "bold" }));
        parts.push(renderMultilineText(lines, cx, cy + 10, { fontSize: 11.5, fontWeight: "bold" }));
      } else {
        parts.push(renderMultilineText(lines, cx, cy, { fontSize: 12, fontWeight: "bold" }));
      }
      break;
    }

    case "external_entity": {
      parts.push(`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.8"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 12, fontWeight: "bold" }));
      break;
    }

    case "datastore": {
      const x2 = x + w;
      const y2 = y + h;
      const codeW = node.storeCode ? 34 : 0;
      parts.push(`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" fill="#FFFFFF" stroke="none"/>`);
      parts.push(`<line x1="${x.toFixed(1)}" y1="${y.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y.toFixed(1)}" stroke="#000000" stroke-width="1.6"/>`);
      parts.push(`<line x1="${x.toFixed(1)}" y1="${y2.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="#000000" stroke-width="1.6"/>`);
      parts.push(`<line x1="${x.toFixed(1)}" y1="${y.toFixed(1)}" x2="${x.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="#000000" stroke-width="1.6"/>`);
      if (node.storeCode) {
        parts.push(`<line x1="${(x + codeW).toFixed(1)}" y1="${y.toFixed(1)}" x2="${(x + codeW).toFixed(1)}" y2="${y2.toFixed(1)}" stroke="#000000" stroke-width="1.3"/>`);
        parts.push(renderMultilineText([node.storeCode], x + codeW / 2, cy, { fontSize: 11, fontWeight: "bold" }));
        parts.push(renderMultilineText(lines, x + codeW + (w - codeW) / 2, cy, { fontSize: 11.5 }));
      } else {
        parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11.5 }));
      }
      break;
    }

    case "entity": {
      parts.push(`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.7"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 12, fontWeight: "bold" }));
      break;
    }

    case "weak_entity": {
      parts.push(`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>`);
      parts.push(`<rect x="${(x + 4).toFixed(1)}" y="${(y + 4).toFixed(1)}" width="${(w - 8).toFixed(1)}" height="${(h - 8).toFixed(1)}" fill="none" stroke="#000000" stroke-width="1.2"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11.5, fontWeight: "bold" }));
      break;
    }

    case "relationship":
    case "decision": {
      const pts = `${cx.toFixed(1)},${y.toFixed(1)} ${(x + w).toFixed(1)},${cy.toFixed(1)} ${cx.toFixed(1)},${(y + h).toFixed(1)} ${x.toFixed(1)},${cy.toFixed(1)}`;
      parts.push(`<polygon points="${pts}" fill="#FFFFFF" stroke="#000000" stroke-width="1.5"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11 }));
      break;
    }

    case "weak_relationship": {
      const pts1 = `${cx.toFixed(1)},${y.toFixed(1)} ${(x + w).toFixed(1)},${cy.toFixed(1)} ${cx.toFixed(1)},${(y + h).toFixed(1)} ${x.toFixed(1)},${cy.toFixed(1)}`;
      const pad = 5;
      const pts2 = `${cx.toFixed(1)},${(y + pad).toFixed(1)} ${(x + w - pad).toFixed(1)},${cy.toFixed(1)} ${cx.toFixed(1)},${(y + h - pad).toFixed(1)} ${(x + pad).toFixed(1)},${cy.toFixed(1)}`;
      parts.push(`<polygon points="${pts1}" fill="#FFFFFF" stroke="#000000" stroke-width="1.5"/>`);
      parts.push(`<polygon points="${pts2}" fill="none" stroke="#000000" stroke-width="1.1"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11 }));
      break;
    }

    case "attribute": {
      parts.push(`<ellipse cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" rx="${(w / 2).toFixed(1)}" ry="${(h / 2).toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.3"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11 }));
      break;
    }

    case "pk_attribute": {
      parts.push(`<ellipse cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" rx="${(w / 2).toFixed(1)}" ry="${(h / 2).toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.5"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11, fontWeight: "bold", textDecoration: "underline" }));
      const ulHalf = Math.min(w * 0.36, Math.max(...lines.map((l) => l.length)) * 3.4);
      const ulY = cy + (lines.length * 15) / 2 + 1;
      parts.push(`<line x1="${(cx - ulHalf).toFixed(1)}" y1="${ulY.toFixed(1)}" x2="${(cx + ulHalf).toFixed(1)}" y2="${ulY.toFixed(1)}" stroke="#000000" stroke-width="1.1"/>`);
      break;
    }

    case "multivalue_attribute": {
      parts.push(`<ellipse cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" rx="${(w / 2).toFixed(1)}" ry="${(h / 2).toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.3"/>`);
      parts.push(`<ellipse cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" rx="${(w / 2 - 4).toFixed(1)}" ry="${(h / 2 - 4).toFixed(1)}" fill="none" stroke="#000000" stroke-width="1.1"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11 }));
      break;
    }

    case "derived_attribute": {
      parts.push(`<ellipse cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" rx="${(w / 2).toFixed(1)}" ry="${(h / 2).toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.3" stroke-dasharray="5,3"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11 }));
      break;
    }

    case "terminator": {
      const rx = h / 2;
      parts.push(`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" rx="${rx.toFixed(1)}" ry="${rx.toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 12, fontWeight: "bold" }));
      break;
    }

    case "io": {
      const skew = 16;
      const pts = `${(x + skew).toFixed(1)},${y.toFixed(1)} ${(x + w).toFixed(1)},${y.toFixed(1)} ${(x + w - skew).toFixed(1)},${(y + h).toFixed(1)} ${x.toFixed(1)},${(y + h).toFixed(1)}`;
      parts.push(`<polygon points="${pts}" fill="#FFFFFF" stroke="#000000" stroke-width="1.5"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11.5 }));
      break;
    }

    case "database": {
      const ry = 10;
      const topCy = y + ry;
      const botCy = y + h - ry;
      parts.push(`<path d="M ${x.toFixed(1)} ${topCy.toFixed(1)} L ${x.toFixed(1)} ${botCy.toFixed(1)} A ${(w / 2).toFixed(1)} ${ry} 0 0 0 ${(x + w).toFixed(1)} ${botCy.toFixed(1)} L ${(x + w).toFixed(1)} ${topCy.toFixed(1)} Z" fill="#FFFFFF" stroke="#000000" stroke-width="1.5"/>`);
      parts.push(`<ellipse cx="${cx.toFixed(1)}" cy="${topCy.toFixed(1)}" rx="${(w / 2).toFixed(1)}" ry="${ry}" fill="#FFFFFF" stroke="#000000" stroke-width="1.5"/>`);
      parts.push(renderMultilineText(lines, cx, cy + 4, { fontSize: 11.5, fontWeight: "bold" }));
      break;
    }

    case "process":
    case "box":
    default: {
      parts.push(`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.5"/>`);
      parts.push(renderMultilineText(lines, cx, cy, { fontSize: 11.5 }));
      break;
    }
  }

  parts.push(`</g>`);
  return parts.join("\n");
}

function renderGroupSvg(group) {
  const { x, y, width: w, height: h, label } = group;
  const lines = wrapText(label || group.id, 38);
  const parts = [`<g class="group" data-id="${escapeXml(group.id)}">`];
  parts.push(
    `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>`
  );
  if (label) {
    parts.push(
      renderMultilineText(lines, x + 12, y + 18 + ((lines.length - 1) * 7), {
        fontSize: 12,
        fontWeight: "bold",
        anchor: "start",
        lineHeight: 15,
      })
    );
  }
  parts.push(`</g>`);
  return parts.join("\n");
}

function renderArrowheadSvg(pFrom, pTo, open = false) {
  const dx = pTo.x - pFrom.x;
  const dy = pTo.y - pFrom.y;
  const len = Math.hypot(dx, dy);
  if (len < 0.01) return "";
  const ux = dx / len;
  const uy = dy / len;
  const size = 9;
  const halfW = 4.2;
  const bx = pTo.x - ux * size;
  const by = pTo.y - uy * size;
  const lx = bx - uy * halfW;
  const ly = by + ux * halfW;
  const rx = bx + uy * halfW;
  const ry = by - ux * halfW;

  if (open) {
    return `<polyline points="${lx.toFixed(1)},${ly.toFixed(1)} ${pTo.x.toFixed(1)},${pTo.y.toFixed(1)} ${rx.toFixed(1)},${ry.toFixed(1)}" fill="none" stroke="#000000" stroke-width="1.4"/>`;
  }
  return `<polygon points="${pTo.x.toFixed(1)},${pTo.y.toFixed(1)} ${lx.toFixed(1)},${ly.toFixed(1)} ${rx.toFixed(1)},${ry.toFixed(1)}" fill="#000000"/>`;
}

function renderEdgeSvg(edge) {
  const pts = edge.points || [];
  if (pts.length < 2) return "";

  const style = edge.style || "solid";
  const arrow = edge.arrow ?? "end";
  const drawPts = pts.map((p) => ({ x: p.x, y: p.y }));

  // Pendekkan sedikit ujung garis agar ujung segitiga panah presisi menyentuh tepi node
  if ((arrow === "end" || arrow === "both") && style !== "dashed") {
    const pPrev = drawPts[drawPts.length - 2];
    const pLast = drawPts[drawPts.length - 1];
    const len = Math.hypot(pLast.x - pPrev.x, pLast.y - pPrev.y);
    if (len > 10) {
      drawPts[drawPts.length - 1] = {
        x: pLast.x - ((pLast.x - pPrev.x) / len) * 6,
        y: pLast.y - ((pLast.y - pPrev.y) / len) * 6,
      };
    }
  }
  if ((arrow === "start" || arrow === "both") && style !== "dashed") {
    const pFirst = drawPts[0];
    const pNext = drawPts[1];
    const len = Math.hypot(pNext.x - pFirst.x, pNext.y - pFirst.y);
    if (len > 10) {
      drawPts[0] = {
        x: pFirst.x + ((pNext.x - pFirst.x) / len) * 6,
        y: pFirst.y + ((pNext.y - pFirst.y) / len) * 6,
      };
    }
  }

  const d = drawPts.map((p, idx) => `${idx === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");
  const dashAttr = style === "dashed" ? ' stroke-dasharray="6,4"' : "";
  const parts = [`<g class="edge" data-id="${escapeXml(edge.id)}">`];

  if (style === "double") {
    parts.push(`<path d="${d}" fill="none" stroke="#000000" stroke-width="4.2"/>`);
    parts.push(`<path d="${d}" fill="none" stroke="#FFFFFF" stroke-width="1.6"/>`);
  } else {
    parts.push(`<path d="${d}" fill="none" stroke="#000000" stroke-width="1.35"${dashAttr}/>`);
  }

  // Gambar kepala panah vektor eksplisit (kompatibel 100% di Browser, Inkscape, Word, & PyMuPDF)
  if (arrow === "end" || arrow === "both") {
    parts.push(renderArrowheadSvg(pts[pts.length - 2], pts[pts.length - 1], style === "dashed"));
  }
  if (arrow === "start" || arrow === "both") {
    parts.push(renderArrowheadSvg(pts[1], pts[0], style === "dashed"));
  }

  if (edge.label) {
    let lx, ly;
    if (edge.labelPos) {
      lx = edge.labelPos.x;
      ly = edge.labelPos.y;
    } else {
      // Titik tengah segmen terpanjang pada polyline
      let bestIdx = 0;
      let bestLen = -1;
      for (let i = 0; i < pts.length - 1; i++) {
        const segLen = Math.hypot(pts[i + 1].x - pts[i].x, pts[i + 1].y - pts[i].y);
        if (segLen > bestLen) {
          bestLen = segLen;
          bestIdx = i;
        }
      }
      lx = (pts[bestIdx].x + pts[bestIdx + 1].x) / 2;
      ly = (pts[bestIdx].y + pts[bestIdx + 1].y) / 2;
    }
    const labelLines = wrapText(edge.label, 24);
    const maxLen = Math.max(...labelLines.map((l) => l.length), 1);
    const boxW = maxLen * 6.5 + 10;
    const boxH = labelLines.length * 13 + 6;
    parts.push(
      `<rect x="${(lx - boxW / 2).toFixed(1)}" y="${(ly - boxH / 2).toFixed(1)}" width="${boxW.toFixed(1)}" height="${boxH.toFixed(1)}" fill="#FFFFFF" stroke="none"/>`
    );
    parts.push(renderMultilineText(labelLines, lx, ly, { fontSize: 10.5, fontWeight: edge.boldLabel ? "bold" : "normal", lineHeight: 13 }));
  }

  parts.push(`</g>`);
  return parts.join("\n");
}

function buildSvgDocument(groups, nodes, edges, padding = 28) {
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;

  const track = (x, y) => {
    if (x < minX) minX = x;
    if (y < minY) minY = y;
    if (x > maxX) maxX = x;
    if (y > maxY) maxY = y;
  };

  for (const g of groups) {
    track(g.x, g.y);
    track(g.x + g.width, g.y + g.height);
  }
  for (const n of nodes) {
    track(n.x, n.y);
    track(n.x + n.width, n.y + n.height);
  }
  for (const e of edges) {
    for (const p of e.points || []) track(p.x, p.y);
    if (e.labelPos) {
      track(e.labelPos.x - 45, e.labelPos.y - 12);
      track(e.labelPos.x + 45, e.labelPos.y + 12);
    }
  }

  if (!Number.isFinite(minX)) {
    minX = 0; minY = 0; maxX = 400; maxY = 200;
  }

  const vx = Math.floor(minX - padding);
  const vy = Math.floor(minY - padding);
  const vw = Math.ceil(maxX - minX + padding * 2);
  const vh = Math.ceil(maxY - minY + padding * 2);

  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vx} ${vy} ${vw} ${vh}" width="${vw}" height="${vh}">
  <defs>
    <marker id="arrow-solid" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#000000"/>
    </marker>
    <marker id="arrow-solid-start" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 10 1 L 0 5 L 10 9 z" fill="#000000"/>
    </marker>
    <marker id="arrow-open" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 1 1 L 9 5 L 1 9" fill="none" stroke="#000000" stroke-width="1.4"/>
    </marker>
  </defs>
  <rect x="${vx}" y="${vy}" width="${vw}" height="${vh}" fill="#FFFFFF"/>
  <g class="layer-groups">
${groups.map(renderGroupSvg).join("\n")}
  </g>
  <g class="layer-edges">
${edges.map(renderEdgeSvg).join("\n")}
  </g>
  <g class="layer-nodes">
${nodes.map(renderNodeSvg).join("\n")}
  </g>
</svg>
`;
}

// ============================================================================
// LAYOUT ENGINE 1: ELK.js (Eclipse Layout Kernel)
// ============================================================================

async function layoutWithElk(spec) {
  const elk = new ELK();
  const dirMap = { TB: "DOWN", TD: "DOWN", BT: "UP", LR: "RIGHT", RL: "LEFT" };
  const elkDir = dirMap[(spec.direction || "TB").toUpperCase()] || "DOWN";

  const groupsDef = spec.groups || [];
  const groupIds = new Set(groupsDef.map((g) => g.id));
  const nodeMeta = new Map();

  const makeElkNode = (n) => {
    const dim = defaultNodeDimensions(n);
    const width = n.width || dim.width;
    const height = n.height || dim.height;
    nodeMeta.set(n.id, { ...n, width, height });
    return { id: n.id, width, height };
  };

  // Bangun hierarki children untuk grup
  const groupChildrenMap = new Map();
  for (const g of groupsDef) groupChildrenMap.set(g.id, []);

  const topLevelNodes = [];
  for (const n of spec.nodes || []) {
    const en = makeElkNode(n);
    if (n.group && groupIds.has(n.group)) {
      groupChildrenMap.get(n.group).push(en);
    } else {
      topLevelNodes.push(en);
    }
  }

  for (const g of groupsDef) {
    const headerLines = wrapText(g.label || g.id, 38).length;
    const topPad = 26 + headerLines * 16;
    const gDirection = dirMap[(g.direction || spec.direction || "TB").toUpperCase()] || elkDir;
    topLevelNodes.push({
      id: g.id,
      layoutOptions: {
        "elk.padding": `[top=${topPad},left=24,bottom=24,right=24]`,
        "elk.direction": gDirection,
        "elk.spacing.nodeNode": String(g.nodeSpacing ?? 28),
        "elk.layered.spacing.nodeNodeBetweenLayers": String(g.layerSpacing ?? 45),
      },
      children: groupChildrenMap.get(g.id),
    });
  }

  const defaultRouting =
    spec.diagramType === "usecase" || spec.diagramType === "erd" ? "POLYLINE" : "ORTHOGONAL";

  const elkGraph = {
    id: "root",
    layoutOptions: {
      "elk.algorithm": "layered",
      "elk.direction": elkDir,
      "elk.hierarchyHandling": "INCLUDE_CHILDREN",
      "elk.edgeRouting": defaultRouting,
      "elk.spacing.nodeNode": String(spec.nodeSpacing ?? 36),
      "elk.layered.spacing.nodeNodeBetweenLayers": String(spec.layerSpacing ?? 60),
      "elk.spacing.edgeNode": "22",
      "elk.spacing.edgeEdge": "16",
      "elk.layered.nodePlacement.strategy": "NETWORK_SIMPLEX",
      ...(spec.elkOptions || {}),
    },
    children: topLevelNodes,
    edges: (spec.edges || []).map((e, idx) => {
      const edgeObj = {
        id: e.id || `e_${idx}`,
        sources: [e.source],
        targets: [e.target],
      };
      if (e.label) {
        const lines = wrapText(e.label, 24);
        const maxLen = Math.max(...lines.map((l) => l.length), 1);
        edgeObj.labels = [
          {
            text: e.label,
            width: maxLen * 6.5 + 10,
            height: lines.length * 13 + 6,
          },
        ];
      }
      return edgeObj;
    }),
  };

  const laidOut = await elk.layout(elkGraph);

  const outGroups = [];
  const outNodes = [];
  const groupOffset = new Map();

  for (const child of laidOut.children || []) {
    if (groupIds.has(child.id)) {
      const gDef = groupsDef.find((g) => g.id === child.id);
      outGroups.push({
        ...gDef,
        x: child.x || 0,
        y: child.y || 0,
        width: child.width || 200,
        height: child.height || 200,
      });
      groupOffset.set(child.id, { x: child.x || 0, y: child.y || 0 });
      for (const sub of child.children || []) {
        const m = nodeMeta.get(sub.id);
        outNodes.push({
          ...m,
          x: (child.x || 0) + (sub.x || 0),
          y: (child.y || 0) + (sub.y || 0),
          width: sub.width || m.width,
          height: sub.height || m.height,
        });
      }
    } else {
      const m = nodeMeta.get(child.id);
      outNodes.push({
        ...m,
        x: child.x || 0,
        y: child.y || 0,
        width: child.width || m.width,
        height: child.height || m.height,
      });
    }
  }

  const edgeDefMap = new Map((spec.edges || []).map((e, idx) => [e.id || `e_${idx}`, e]));
  const outEdges = [];

  const collectEdges = (container, ox = 0, oy = 0) => {
    for (const e of container.edges || []) {
      const def = edgeDefMap.get(e.id) || {};
      const pts = [];
      for (const sec of e.sections || []) {
        if (sec.startPoint) pts.push({ x: sec.startPoint.x + ox, y: sec.startPoint.y + oy });
        for (const bp of sec.bendPoints || []) pts.push({ x: bp.x + ox, y: bp.y + oy });
        if (sec.endPoint) pts.push({ x: sec.endPoint.x + ox, y: sec.endPoint.y + oy });
      }
      let labelPos = null;
      if (e.labels && e.labels[0] && Number.isFinite(e.labels[0].x)) {
        const lbl = e.labels[0];
        labelPos = { x: lbl.x + ox + (lbl.width || 0) / 2, y: lbl.y + oy + (lbl.height || 0) / 2 };
      }
      outEdges.push({ ...def, id: e.id, points: pts, labelPos });
    }
    for (const ch of container.children || []) {
      if (ch.edges && ch.edges.length > 0) {
        collectEdges(ch, ox + (ch.x || 0), oy + (ch.y || 0));
      }
    }
  };
  collectEdges(laidOut, 0, 0);

  return { groups: outGroups, nodes: outNodes, edges: outEdges };
}

// ============================================================================
// LAYOUT ENGINE 2: DAGRE (@dagrejs/dagre)
// ============================================================================

function layoutWithDagre(spec) {
  const g = new dagre.graphlib.Graph({ compound: true, multigraph: true });
  const dir = (spec.direction || "TB").toUpperCase();
  const rankdir = dir === "TD" ? "TB" : dir;

  g.setGraph({
    rankdir,
    nodesep: spec.nodeSpacing ?? 44,
    ranksep: spec.layerSpacing ?? 65,
    edgesep: 24,
    marginx: 20,
    marginy: 20,
  });
  g.setDefaultEdgeLabel(() => ({}));

  const groupsDef = spec.groups || [];
  for (const grp of groupsDef) {
    g.setNode(grp.id, { label: grp.label || grp.id, clusterLabelPos: "top" });
  }

  const nodeMeta = new Map();
  for (const n of spec.nodes || []) {
    const dim = defaultNodeDimensions(n);
    const width = n.width || dim.width;
    const height = n.height || dim.height;
    nodeMeta.set(n.id, { ...n, width, height });
    g.setNode(n.id, { width, height });
    if (n.group) {
      g.setParent(n.id, n.group);
    }
  }

  const edgeMeta = new Map();
  (spec.edges || []).forEach((e, idx) => {
    const eid = e.id || `e_${idx}`;
    edgeMeta.set(eid, e);
    const labelW = e.label ? Math.min(180, e.label.length * 6.5 + 10) : 0;
    const labelH = e.label ? 18 : 0;
    g.setEdge(e.source, e.target, { width: labelW, height: labelH, labelpos: "c" }, eid);
  });

  dagre.layout(g);

  const outGroups = [];
  for (const grp of groupsDef) {
    const gn = g.node(grp.id);
    if (gn) {
      const headerPad = 28;
      outGroups.push({
        ...grp,
        x: gn.x - gn.width / 2 - 14,
        y: gn.y - gn.height / 2 - headerPad,
        width: gn.width + 28,
        height: gn.height + headerPad + 14,
      });
    }
  }

  const outNodes = [];
  for (const [id, m] of nodeMeta.entries()) {
    const dn = g.node(id);
    if (dn) {
      outNodes.push({
        ...m,
        x: dn.x - dn.width / 2,
        y: dn.y - dn.height / 2,
        width: dn.width,
        height: dn.height,
      });
    }
  }

  const outEdges = [];
  for (const edgeObj of g.edges()) {
    const ed = g.edge(edgeObj);
    const def = edgeMeta.get(edgeObj.name) || {};
    outEdges.push({
      ...def,
      id: edgeObj.name,
      points: ed.points || [],
      labelPos: Number.isFinite(ed.x) && Number.isFinite(ed.y) ? { x: ed.x, y: ed.y } : null,
    });
  }

  return { groups: outGroups, nodes: outNodes, edges: outEdges };
}

// ============================================================================
// REACT FLOW INTERACTIVE HTML GENERATOR (ELK.js / Dagre Pre-Laid-Out)
// ============================================================================

function generateReactFlowHtml(spec, layoutResult, svgContent) {
  const rfNodes = [
    ...layoutResult.groups.map((g) => ({
      id: g.id,
      type: "group",
      position: { x: Math.round(g.x), y: Math.round(g.y) },
      style: {
        width: Math.round(g.width),
        height: Math.round(g.height),
        background: "#ffffff",
        border: "1.6px solid #000000",
        borderRadius: 0,
        fontFamily: FONT_FAMILY,
        fontWeight: "bold",
        padding: 8,
      },
      data: { label: g.label || g.id },
    })),
    ...layoutResult.nodes.map((n) => ({
      id: n.id,
      position: { x: Math.round(n.x), y: Math.round(n.y) },
      style: {
        width: Math.round(n.width),
        height: Math.round(n.height),
        background: "#ffffff",
        color: "#000000",
        border: "1.5px solid #000000",
        borderRadius: n.shape === "usecase" || n.shape === "attribute" || n.shape === "pk_attribute" || n.shape === "dfd_process" ? "50%" : n.shape === "terminator" ? "999px" : "0px",
        fontFamily: FONT_FAMILY,
        fontSize: "12px",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        textAlign: "center",
      },
      data: { label: n.label || n.id, shape: n.shape || "process" },
    })),
  ];

  const rfEdges = layoutResult.edges.map((e) => ({
    id: e.id,
    source: e.source,
    target: e.target,
    label: e.label || "",
    type: "smoothstep",
    style: {
      stroke: "#000000",
      strokeWidth: 1.4,
      strokeDasharray: e.style === "dashed" ? "6,4" : undefined,
    },
    labelStyle: { fontFamily: FONT_FAMILY, fontSize: 11, fill: "#000000" },
    labelBgStyle: { fill: "#ffffff" },
  }));

  const payload = JSON.stringify({ title: spec.title || "Diagram Skripsi", layout: spec.layout || "elk", nodes: rfNodes, edges: rfEdges }, null, 2);

  return `<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8" />
  <title>${escapeXml(spec.title || "Preview Diagram Skripsi (React Flow + ELK/Dagre)")}</title>
  <style>
    body { margin: 0; font-family: 'Times New Roman', serif; background: #f8f8f8; color: #000; }
    header { display: flex; justify-content: space-between; align-items: center; padding: 10px 18px; background: #fff; border-bottom: 1px solid #000; }
    .badge { font-size: 12px; border: 1px solid #000; padding: 2px 8px; }
    main { display: grid; grid-template-columns: 1fr; padding: 20px; place-items: center; }
    .canvas { background: #fff; border: 1px solid #000; padding: 16px; max-width: 96vw; overflow: auto; }
    details { width: 92vw; max-width: 960px; margin-top: 16px; background: #fff; border: 1px solid #000; padding: 10px 14px; }
    pre { font-size: 11px; max-height: 300px; overflow: auto; }
  </style>
</head>
<body>
  <header>
    <strong>${escapeXml(spec.title || "Diagram Teknis Skripsi Informatika")}</strong>
    <span class="badge">Engine: React Flow Schema + ${(spec.layout || "elk").toUpperCase()} -> SVG Otomatis</span>
  </header>
  <main>
    <div class="canvas">
      ${svgContent}
    </div>
    <details>
      <summary><strong>React Flow Graph JSON (Nodes &amp; Edges dengan Koordinat ${(spec.layout || "elk").toUpperCase()})</strong></summary>
      <pre>${escapeXml(payload)}</pre>
    </details>
  </main>
</body>
</html>`;
}

// ============================================================================
// ENGINE 3: GRAPHVIZ (.dot / .gv -> .svg via Native `dot` atau @viz-js/viz WASM)
// ============================================================================

async function renderGraphvizToSvg(dotSource, engine = "dot") {
  // Gunakan native Graphviz CLI jika terpasang, jika tidak pakai @viz-js/viz (WASM offline)
  if (commandExists(engine)) {
    const svg = execFileSync(engine, ["-Tsvg"], {
      input: dotSource,
      encoding: "utf-8",
      maxBuffer: 20 * 1024 * 1024,
    });
    return normalizeGraphvizSvg(svg);
  }
  const viz = await vizInstance();
  const svg = viz.renderString(dotSource, { format: "svg", engine });
  return normalizeGraphvizSvg(svg);
}

function normalizeGraphvizSvg(svgText) {
  // Bersihkan komentar XML/DOCTYPE agar ringan & konsisten saat dirender browser/Word
  let cleaned = svgText.replace(/<!DOCTYPE[\s\S]*?>/i, "").trim();
  if (!cleaned.startsWith("<?xml")) {
    cleaned = `<?xml version="1.0" encoding="UTF-8"?>\n${cleaned}`;
  }
  return cleaned;
}

// ============================================================================
// ENGINE 4: D2 (.d2 -> .svg via `d2` CLI)
// ============================================================================

function renderD2ToSvg(inputPath, outputPath, layout = "elk") {
  if (!commandExists("d2")) {
    throw new Error(
      "CLI 'd2' belum terpasang di PATH sistem. Pasang via: winget install Terrastruct.D2 (atau gunakan format .dot Graphviz / .flow.json ELK.js yang sudah siap offline)."
    );
  }
  execFileSync("d2", [`--layout=${layout}`, "--theme=0", "--pad=24", inputPath, outputPath], {
    stdio: "inherit",
  });
  return fs.readFileSync(outputPath, "utf-8");
}

// ============================================================================
// CLI ENTRYPOINT
// ============================================================================

async function main() {
  const args = process.argv.slice(2);
  if (args.length < 1 || args.includes("--help") || args.includes("-h")) {
    console.log(`
Auto-SVG Academic Diagram Engine (ELK.js / Dagre / React Flow / Graphviz / D2)
Penggunaan:
  node render.mjs <input.(flow.json|dot|gv|d2)> [output.svg] [--layout=elk|dagre] [--gv-engine=dot|neato|fdp] [--reactflow-html=<out.html>]
`);
    process.exit(0);
  }

  const positional = args.filter((a) => !a.startsWith("--"));
  const flags = Object.fromEntries(
    args
      .filter((a) => a.startsWith("--"))
      .map((a) => {
        const [k, ...rest] = a.slice(2).split("=");
        return [k, rest.length ? rest.join("=") : true];
      })
  );

  const inputPath = path.resolve(positional[0]);
  if (!fs.existsSync(inputPath)) {
    console.error(`[-] File input tidak ditemukan: ${inputPath}`);
    process.exit(1);
  }

  const ext = path.extname(inputPath).toLowerCase();
  const baseNoExt = inputPath.replace(/\.(flow|diagram)\.json$/i, "").replace(/\.[^.]+$/, "");
  const outputPath = path.resolve(positional[1] || `${baseNoExt}.svg`);
  fs.mkdirSync(path.dirname(outputPath), { recursive: true });

  if (ext === ".dot" || ext === ".gv") {
    const dotSource = fs.readFileSync(inputPath, "utf-8");
    const gvEngine = typeof flags["gv-engine"] === "string" ? flags["gv-engine"] : "dot";
    const svg = await renderGraphvizToSvg(dotSource, gvEngine);
    fs.writeFileSync(outputPath, svg, "utf-8");
    console.log(`[+] Graphviz (${gvEngine}) -> SVG tersimpan: ${outputPath}`);
    return;
  }

  if (ext === ".d2") {
    const d2Layout = typeof flags.layout === "string" ? flags.layout : "elk";
    renderD2ToSvg(inputPath, outputPath, d2Layout);
    console.log(`[+] D2 (${d2Layout}) -> SVG tersimpan: ${outputPath}`);
    return;
  }

  if (ext === ".json") {
    const spec = JSON.parse(fs.readFileSync(inputPath, "utf-8"));
    const layoutMode = (typeof flags.layout === "string" ? flags.layout : spec.layout || "elk").toLowerCase();
    const layoutResult = layoutMode === "dagre" ? layoutWithDagre(spec) : await layoutWithElk(spec);
    const svg = buildSvgDocument(layoutResult.groups, layoutResult.nodes, layoutResult.edges);
    fs.writeFileSync(outputPath, svg, "utf-8");
    console.log(`[+] React Flow Schema + ${layoutMode.toUpperCase()} -> SVG tersimpan: ${outputPath}`);

    if (typeof flags["reactflow-html"] === "string") {
      const htmlPath = path.resolve(flags["reactflow-html"]);
      fs.mkdirSync(path.dirname(htmlPath), { recursive: true });
      fs.writeFileSync(htmlPath, generateReactFlowHtml(spec, layoutResult, svg), "utf-8");
      console.log(`[+] Preview HTML React Flow tersimpan: ${htmlPath}`);
    }
    return;
  }

  console.error(`[-] Ekstensi file tidak didukung: ${ext}. Gunakan .flow.json, .dot, .gv, atau .d2.`);
  process.exit(1);
}

main().catch((err) => {
  console.error(`[-] Error render diagram: ${err.message}`);
  process.exit(1);
});
