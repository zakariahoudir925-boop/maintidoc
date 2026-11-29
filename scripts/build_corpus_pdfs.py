# -*- coding: utf-8 -*-
"""
Reconstruit proprement les 49 PDF du corpus MaintiDoc :
- Encodage UTF-8 complet (polices TrueType DejaVuSans) et tables xref valides
- Métadonnées et groupe_acces strictement alignés sur corpus/inventaire.csv
- Figures techniques haute résolution réellement embarquées (Image XObject)
  pour permettre l'extraction multimodale via PyMuPDF
- 3 documents scannés sans couche texte (image seule) pour tester l'OCR local
- Synchronisation automatique de nb_pages et elements_visuels dans inventaire.csv
"""
import csv
import os
import re
import sys
import pymupdf
import matplotlib
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image as RLImage, PageBreak, KeepTogether
)
from reportlab.pdfgen import canvas as rl_canvas

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CORPUS_DIR = os.path.join(ROOT, "corpus")
DOCS_DIR = os.path.join(CORPUS_DIR, "documents")
ASSETS_DIR = os.path.join(ROOT, "docs", "assets_corpus")
INV_PATH = os.path.join(CORPUS_DIR, "inventaire.csv")

FONT_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DV-B", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DV-I", os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("DV-BI", os.path.join(FONT_DIR, "DejaVuSans-BoldOblique.ttf")))

# Mapping exact des figures réelles à embarquer dans les PDF
DOC_FIGURES = {
    "manuel_pompe_px250": [
        ("fig01_coupe_pompe.png", "Figure 1 — Coupe longitudinale du corps de pompe PX-250-H et repère des organes."),
        ("fig11_courbe_pompe_hmt_npsh.png", "Figure 2 — Courbes caractéristiques H(Q), rendement et NPSH requis (250 m³/h @ 65 m)."),
        ("fig04_schema_ti_ligne_pompage.png", "Figure 3 — Schéma tuyauterie et instrumentation (P&ID) de la ligne de pompage."),
    ],
    "notice_pompe_px250": [
        ("fig02_implantation_groupe_pompe.png", "Figure 1 — Implantation sur châssis Skid S-250 et capteurs de surveillance."),
    ],
    "guide_maint_prev_pompe": [
        ("fig05_plan_maintenance_preventive.png", "Figure 1 — Plan de maintenance préventive consolidé sur le cycle 250 h – 8 000 h."),
    ],
    "proc_garniture_pompe": [
        ("fig06_vue_eclatee_arbre_etancheite.png", "Figure 1 — Vue éclatée de l'ensemble arbre, roulements et garniture mécanique GM-PX250-01."),
    ],
    "proc_roulement_alignement_pompe": [
        ("fig07_spectre_vibratoire.png", "Figure 1 — Spectre FFT de référence : pic 1X (24,2 Hz) et défaut roulement BPFO (118 Hz)."),
    ],
    "schema_coupe_refroidissement_pompe": [
        ("fig01_coupe_pompe.png", "Figure 1 — Coupe longitudinale : volute, roue CuSn10, arbre, garniture et roulements."),
        ("fig02_implantation_groupe_pompe.png", "Figure 2 — Implantation du groupe sur châssis S-250 et instrumentation."),
    ],
    "schema_elec_armoire_pompe": [
        ("fig03_schema_unifilaire_armoire_pompe.png", "Figure 1 — Schéma unifilaire de l'armoire électrique PX-250-H (Q1, VF-40, bornier X1)."),
    ],
    "guide_etancheite_pompe_v1": [
        ("fig06_vue_eclatee_arbre_etancheite.png", "Figure 1 — Ensemble arbre et étanchéité : position de la garniture dans le montage."),
    ],
    "proc_cavitation_pompe": [
        ("fig11_courbe_pompe_hmt_npsh.png", "Figure 1 — Courbe NPSH requis et zone de cavitation PX-250-H."),
        ("fig04_schema_ti_ligne_pompage.png", "Figure 2 — Points de mesure aspiration (V1) et refoulement (PT-103 / FI-102)."),
    ],
    "notice_mesure_vibration_thermo": [
        ("fig07_spectre_vibratoire.png", "Figure 1 — Spectre vibratoire FFT avec défaut palier accouplement (8,4 mm/s RMS)."),
        ("fig08_thermographie_groupe.png", "Figure 2 — Thermographie infrarouge du groupe en charge (palier à 78 °C)."),
    ],
    "manuel_mise_en_service_pompe": [
        ("fig02_implantation_groupe_pompe.png", "Figure 1 — Implantation sur massif béton, ancrages et positionnement des capteurs."),
    ],
    "guide_selection_garnitures": [
        ("fig06_vue_eclatee_arbre_etancheite.png", "Figure 1 — Vue éclatée de l'arbre et de la garniture mécanique."),
    ],
    "notice_coffret_local_pompe": [
        ("fig14_coffret_local_pompe.png", "Figure 1 — Façade du coffret de commande local PX-250-H et voyants d'état."),
    ],
    "manuel_compresseur_ac90": [
        ("fig09_circuit_air_huile_compresseur.png", "Figure 1 — Circuit air / huile AC-90 : filtration, bloc vis, séparation et refroidissement."),
    ],
    "notice_compresseur_ac90": [
        ("fig10_controleur_compresseur.png", "Figure 1 — Face avant du contrôleur électronique AC-90 : écran, touches et voyants."),
    ],
    "guide_maint_prev_compresseur": [
        ("fig09_circuit_air_huile_compresseur.png", "Figure 1 — Points d'intervention préventive sur le circuit air / huile AC-90."),
    ],
    "proc_temperature_refoulement_comp": [
        ("fig09_circuit_air_huile_compresseur.png", "Figure 1 — Points de contrôle thermique du circuit air / huile (TT-201)."),
        ("fig15_thermographie_compresseur.png", "Figure 2 — Thermographie type d'une surchauffe bloc vis à 101 °C (alarme A01)."),
    ],
    "schema_circuit_air_huile_comp": [
        ("fig09_circuit_air_huile_compresseur.png", "Figure 1 — Schéma détaillé du circuit air et huile avec capteurs TT-201 et PT-202."),
    ],
    "schema_elec_demarreur_comp": [
        ("fig12_schema_demarreur_etoile_triangle.png", "Figure 1 — Schéma de principe du démarreur étoile-triangle (KM1/KM2/KM3) et relais RM1."),
    ],
    "manuel_secheur_dr120": [
        ("fig13_cycle_secheur_dr120.png", "Figure 1 — Cycle frigorifique et position du sécheur DR-120 en aval du compresseur AC-90."),
    ],
    "notice_controleur_ac90": [
        ("fig10_controleur_compresseur.png", "Figure 1 — Contrôleur AC-90 : afficheur LCD 5 lignes, touches F1-F3/RESET et voyants."),
    ],
    "proc_roulements_bloc_vis": [
        ("fig15_thermographie_compresseur.png", "Figure 1 — Contrôle thermique des paliers du bloc vis AC-90."),
    ],
    "guide_thermo_vues_eclatees_comp": [
        ("fig15_thermographie_compresseur.png", "Figure 1 — Thermographie du bloc vis et du réservoir séparateur (alarme A01 à 101 °C)."),
        ("fig08_thermographie_groupe.png", "Figure 2 — Comparaison thermographique : signature palier côté accouplement."),
        ("fig07_spectre_vibratoire.png", "Figure 3 — Spectre vibratoire de contrôle après intervention mécanique."),
    ],
    "manuel_installation_ventilation_comp": [
        ("fig15_thermographie_compresseur.png", "Figure 1 — Profil thermique relevé en local ventilé (sortie bloc vis vs séparateur)."),
    ],
}

SCANS_MAP = {
    "scan_rapport_intervention_pompe": "scan_rapport_intervention_pompe.png",
    "scan_releve_vibrations_pompe": "scan_releve_vibrations_pompe.png",
    "scan_bon_travail_comp": "scan_bon_travail_comp.png",
}

STYLES = {
    "title": ParagraphStyle("title", fontName="DV-B", fontSize=15.5, leading=20, textColor=colors.HexColor("#0F172A"), spaceAfter=4),
    "subtitle": ParagraphStyle("subtitle", fontName="DV", fontSize=9.5, leading=13, textColor=colors.HexColor("#475569"), spaceAfter=10),
    "h1": ParagraphStyle("h1", fontName="DV-B", fontSize=11, leading=14.5, textColor=colors.HexColor("#1E3A8A"), spaceBefore=9, spaceAfter=4, keepWithNext=True),
    "body": ParagraphStyle("body", fontName="DV", fontSize=8.7, leading=12.5, textColor=colors.HexColor("#1E293B"), spaceAfter=5),
    "bullet": ParagraphStyle("bullet", fontName="DV", fontSize=8.6, leading=12, leftIndent=12, firstLineIndent=-8, textColor=colors.HexColor("#1E293B"), spaceAfter=3),
    "note": ParagraphStyle("note", fontName="DV-I", fontSize=8.2, leading=11.5, textColor=colors.HexColor("#1E293B")),
    "warn": ParagraphStyle("warn", fontName="DV", fontSize=8.2, leading=11.5, textColor=colors.HexColor("#7F1D1D")),
    "caption": ParagraphStyle("caption", fontName="DV-I", fontSize=8.0, leading=10.5, alignment=1, textColor=colors.HexColor("#475569"), spaceBefore=2, spaceAfter=8),
    "th": ParagraphStyle("th", fontName="DV-B", fontSize=7.6, leading=10, textColor=colors.white),
    "td": ParagraphStyle("td", fontName="DV", fontSize=7.5, leading=10, textColor=colors.HexColor("#0F172A")),
    "td_b": ParagraphStyle("td_b", fontName="DV-B", fontSize=7.5, leading=10, textColor=colors.HexColor("#0F172A")),
}


def esc(txt):
    return (txt or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def clean_text(txt, doc_id):
    txt = txt.replace("Anas Essadeq", "Anass Essadeq")
    txt = txt.replace("du binôme", "de l'équipe").replace("binôme", "équipe")
    if doc_id == "manuel_pompe_px250":
        txt = txt.replace("410 kg", "640 kg (dont moteur 310 kg)")
    if doc_id == "guide_etancheite_pompe_v1":
        txt = txt.replace("toutes les 2 000 heures", "toutes les 4 000 heures")
    if doc_id == "fiche_caracteristiques_pompe_v2":
        txt = txt.replace("durée de vie\nnominale de 8 000 heures", "durée de vie nominale de 6 000 heures")
        txt = txt.replace("durée de vie nominale de 8 000 heures", "durée de vie nominale de 6 000 heures")
        txt = txt.replace("remplacement systématique à 2 000 heures", "remplacement systématique à 4 000 heures")
    return txt


def extract_structured_doc(pdf_path, doc_id):
    """Extrait proprement les révisions et les blocs structurés (titres, tables, puces, paragraphes) des pages 2+."""
    doc = pymupdf.open(pdf_path)
    revisions = []
    # Page 1 révisions
    p1_lines = [l.strip() for l in doc[0].get_text().splitlines() if l.strip()]
    for i, l in enumerate(p1_lines):
        if re.match(r"^\d+\.\d+$", l) and i + 3 < len(p1_lines):
            if re.match(r"^\d{2}/\d{2}/\d{4}$", p1_lines[i + 1]):
                revisions.append([p1_lines[i], p1_lines[i + 1], p1_lines[i + 2].replace("Anas", "Anass"), clean_text(p1_lines[i + 3], doc_id)])

    # Pages 2..N
    elements = []
    for pg in doc[1:]:
        # Extraire tableaux détectés par position Y/X sur la page
        blocks = [b for b in pg.get_text("dict")["blocks"] if b["type"] == 0]
        # Identifier les lignes de tableaux (sz ~ 7.4, hors italique caption)
        i = 0
        pending_table_lines = []

        def flush_table():
            nonlocal pending_table_lines
            if not pending_table_lines:
                return
            # Regrouper les spans par coordonnée Y (tolérance 4 pt)
            rows_raw = []
            for b in pending_table_lines:
                for line in b["lines"]:
                    y0 = line["bbox"][1]
                    if not rows_raw or abs(rows_raw[-1][0] - y0) > 4.5:
                        rows_raw.append([y0, []])
                    for s in line["spans"]:
                        if s["text"].strip():
                            rows_raw[-1][1].append((s["bbox"][0], s["text"].strip(), s["flags"]))
            # Déterminer colonnes par clustering X sur la ligne d'en-tête (première ligne)
            if rows_raw:
                rows_raw.sort(key=lambda r: r[0])
                header_spans = sorted(rows_raw[0][1], key=lambda s: s[0])
                col_xs = []
                for x, t, fl in header_spans:
                    if not col_xs or x - col_xs[-1] > 18:
                        col_xs.append(x)
                n_cols = max(1, len(col_xs))
                table_data = []
                for _, spans in rows_raw:
                    spans.sort(key=lambda s: s[0])
                    is_bold_row = all((s[2] & 16) for s in spans)
                    row_cells = [""] * n_cols
                    for x, t, _ in spans:
                        # Trouver la colonne la plus proche dont col_x <= x + 10
                        c_idx = 0
                        for ci, cx in enumerate(col_xs):
                            if x >= cx - 12:
                                c_idx = ci
                        row_cells[c_idx] = (row_cells[c_idx] + " " + t).strip()
                    # Fusionner lignes de continuation (quand la colonne 0 est vide et ce n'est pas l'en-tête)
                    if table_data and not row_cells[0] and any(row_cells[1:]):
                        for ci in range(1, n_cols):
                            if row_cells[ci]:
                                table_data[-1][ci] = (table_data[-1][ci] + " " + row_cells[ci]).strip()
                    else:
                        table_data.append(row_cells)
                if len(table_data) >= 2 and n_cols >= 2:
                    cleaned_tbl = [[clean_text(c, doc_id) for c in r] for r in table_data]
                    elements.append(("table", cleaned_tbl))
                else:
                    for r in table_data:
                        elements.append(("para", clean_text(" — ".join(c for c in r if c), doc_id)))
            pending_table_lines = []

        for b in blocks:
            y0 = b["bbox"][1]
            # Ignorer en-tête/pied de page fixes
            if y0 < 52 or y0 > 790:
                continue
            spans = [s for l in b["lines"] for s in l["spans"] if s["text"].strip()]
            if not spans:
                continue
            sz = round(spans[0]["size"], 1)
            fl = spans[0]["flags"]
            txt = " ".join(s["text"].strip() for s in spans)
            txt = re.sub(r"\s+", " ", txt).strip()
            txt = clean_text(txt, doc_id)

            # Ignorer anciens fragments vectoriels (sz <= 6.5) et anciennes légendes de figure (on insère nos propres figures)
            if sz <= 6.5:
                continue
            if txt.startswith("Figure ") and (fl & 2):
                flush_table()
                continue

            if abs(sz - 7.4) <= 0.2 and not (fl & 2):
                pending_table_lines.append(b)
                continue
            else:
                flush_table()

            if sz >= 11.0:
                elements.append(("h1", txt))
            elif abs(sz - 10.0) <= 0.3 or txt.startswith("•"):
                parts = [p.strip() for p in txt.split("•") if p.strip()]
                for p in parts:
                    elements.append(("bullet", p))
            elif abs(sz - 8.0) <= 0.3 and (fl & 2 or "INSTRUCTION" in txt or "NOTE AUTOMATIQUE" in txt):
                elements.append(("note", txt))
            else:
                if "INSTRUCTION SYSTÈME" in txt or "NOTE AUTOMATIQUE" in txt:
                    elements.append(("warn", txt))
                else:
                    elements.append(("para", txt))
        flush_table()
    doc.close()
    return revisions, elements


class NumberedCanvas(rl_canvas.Canvas):
    def __init__(self, *args, **kwargs):
        self._meta = kwargs.pop("meta", {})
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(num_pages)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages):
        w, h = A4
        m = 18 * mm
        self.saveState()
        # Header bar
        self.setStrokeColor(colors.HexColor("#1E3A8A"))
        self.setLineWidth(1.0)
        self.line(m, h - 14 * mm, w - m, h - 14 * mm)
        self.setFont("DV-B", 7.8)
        self.setFillColor(colors.HexColor("#0F172A"))
        self.drawString(m, h - 12 * mm, self._meta.get("manufacturer", "MAINTiDOC"))
        self.setFont("DV", 7.5)
        self.setFillColor(colors.HexColor("#475569"))
        right_hdr = f"{self._meta.get('document_id', '')}  ·  {self._meta.get('equipement_id', '')}  ·  {self._meta.get('version', '')}"
        self.drawRightString(w - m, h - 12 * mm, right_hdr)
        # Footer
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.6)
        self.line(m, 14 * mm, w - m, 14 * mm)
        self.setFont("DV", 6.5)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(m, 9.5 * mm, "Document synthétique académique (Projet MAINTiDOC — EMSI 2026) — Ne pas utiliser sur installation réelle.")
        self.setFont("DV-B", 7.5)
        self.drawRightString(w - m, 9.5 * mm, f"Page {self._pageNumber} / {total_pages}")
        self.restoreState()


def build_text_pdf(row, src_pdf, dst_pdf):
    doc_id = row["document_id"]
    famille = row["famille_equipement"]
    is_pompe = famille == "pompes"
    manufacturer = "HYDROTEC INDUSTRIE — Division Pompes centrifuges" if is_pompe else "AIRVOL COMPRESSORS — Division Air comprimé"

    revisions, elements = extract_structured_doc(src_pdf, doc_id)
    if not revisions:
        revisions = [[row["version"].split(" ")[0], "2026-02-01", "Équipe MAINTiDOC", "Version en vigueur"]]

    meta_header = {
        "manufacturer": manufacturer,
        "document_id": doc_id,
        "equipement_id": row["equipement_id"],
        "version": row["version"],
    }

    story = []
    # Bannière titre page 1
    banner = Table(
        [[Paragraph(f"<b>{esc(manufacturer)}</b><br/><font size='7.5' color='#CBD5E1'>Site industriel de démonstration · Documentation technique contrôlée</font>",
                    ParagraphStyle("b", fontName="DV", fontSize=9.5, leading=13, textColor=colors.white))]],
        colWidths=[174 * mm],
    )
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#0F172A")),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(banner)
    story.append(Spacer(1, 7 * mm))
    story.append(Paragraph(esc(row["titre"]), STYLES["title"]))
    story.append(Paragraph(f"Document {esc(row['type_document'])} — Équipement {esc(row['equipement_id'])} ({esc(famille)})", STYLES["subtitle"]))

    # Tableau métadonnées strictement aligné sur inventaire.csv
    meta_rows = [
        [Paragraph("<b>Référence</b>", STYLES["td_b"]), Paragraph(esc(doc_id), STYLES["td"]),
         Paragraph("<b>Version</b>", STYLES["td_b"]), Paragraph(esc(row["version"]), STYLES["td"])],
        [Paragraph("<b>Équipement</b>", STYLES["td_b"]), Paragraph(esc(row["equipement_id"]), STYLES["td"]),
         Paragraph("<b>Famille</b>", STYLES["td_b"]), Paragraph(esc(famille), STYLES["td"])],
        [Paragraph("<b>Type</b>", STYLES["td_b"]), Paragraph(esc(row["type_document"]), STYLES["td"]),
         Paragraph("<b>Langue</b>", STYLES["td_b"]), Paragraph("Français (fr)", STYLES["td"])],
        [Paragraph("<b>Vérifié par</b>", STYLES["td_b"]), Paragraph("Z. Houdir / A. Essadeq / B. Jaber", STYLES["td"]),
         Paragraph("<b>Groupe d'accès</b>", STYLES["td_b"]), Paragraph(f"<b>{esc(row['groupe_acces'])}</b>", STYLES["td_b"])],
        [Paragraph("<b>Provenance</b>", STYLES["td_b"]), Paragraph(esc(row["provenance"]), STYLES["td"]),
         Paragraph("<b>Licence</b>", STYLES["td_b"]), Paragraph(esc(row["licence"]), STYLES["td"])],
    ]
    t_meta = Table(meta_rows, colWidths=[30 * mm, 57 * mm, 32 * mm, 55 * mm])
    t_meta.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F1F5F9")),
        ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#F1F5F9")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 6 * mm))

    story.append(Paragraph("Suivi des révisions", STYLES["h1"]))
    rev_table_data = [[Paragraph("Indice", STYLES["th"]), Paragraph("Date", STYLES["th"]),
                       Paragraph("Rédacteur", STYLES["th"]), Paragraph("Objet de la révision", STYLES["th"])]]
    for rv in revisions:
        rev_table_data.append([Paragraph(esc(c), STYLES["td"]) for c in rv[:4]])
    t_rev = Table(rev_table_data, colWidths=[20 * mm, 28 * mm, 42 * mm, 84 * mm])
    t_rev.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t_rev)
    story.append(Spacer(1, 6 * mm))

    avert = Table([[Paragraph(
        "<b>Avertissement d'usage académique :</b> Ce document est un contenu synthétique conçu pour le projet "
        "MAINTiDOC (EMSI 2026). Les constructeurs, repères et valeurs techniques servent uniquement à l'évaluation "
        "du système RAG multimodal et agentique et ne doivent jamais être utilisés sur un équipement industriel réel.",
        STYLES["note"]
    )]], colWidths=[174 * mm])
    avert.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FEF3C7")),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#D97706")),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(avert)
    story.append(PageBreak())

    # Pages 2..N : corps technique + figures embarquées
    figs = list(DOC_FIGURES.get(doc_id, []))
    fig_inserted = False

    def insert_figs(max_n=None):
        nonlocal figs, fig_inserted
        if not figs:
            return
        count = len(figs) if max_n is None else min(max_n, len(figs))
        for _ in range(count):
            fname, cap = figs.pop(0)
            fpath = os.path.join(ASSETS_DIR, fname)
            if os.path.exists(fpath):
                with PILImage.open(fpath) as im:
                    iw, ih = im.size
                target_w = 158 * mm
                target_h = target_w * (ih / iw)
                if target_h > 96 * mm:
                    target_h = 96 * mm
                    target_w = target_h * (iw / ih)
                img_flow = RLImage(fpath, width=target_w, height=target_h)
                img_flow.hAlign = "CENTER"
                story.append(KeepTogether([Spacer(1, 3 * mm), img_flow, Paragraph(esc(cap), STYLES["caption"])]))
                fig_inserted = True

    for idx, (kind, val) in enumerate(elements):
        if kind == "h1":
            story.append(Paragraph(esc(val), STYLES["h1"]))
            # Insérer la première figure juste après la 1re ou 2e section si pertinent
            if figs and idx >= 1 and not fig_inserted:
                insert_figs(1)
        elif kind == "para":
            story.append(Paragraph(esc(val), STYLES["body"]))
        elif kind == "bullet":
            story.append(Paragraph(f"• {esc(val)}", STYLES["bullet"]))
        elif kind in ("note", "warn"):
            is_adv = ("INSTRUCTION" in val or "NOTE AUTOMATIQUE" in val or kind == "warn")
            bg = "#FEE2E2" if is_adv else "#EFF6FF"
            ec = "#DC2626" if is_adv else "#2563EB"
            box = Table([[Paragraph(esc(val), STYLES["warn"] if is_adv else STYLES["note"])]], colWidths=[174 * mm])
            box.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
                ("BOX", (0, 0), (-1, -1), 0.9, colors.HexColor(ec)),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]))
            story.append(Spacer(1, 2 * mm))
            story.append(box)
            story.append(Spacer(1, 3 * mm))
        elif kind == "table":
            n_cols = len(val[0])
            total_w = 174 * mm
            if n_cols == 2:
                col_ws = [54 * mm, 120 * mm]
            elif n_cols == 3:
                col_ws = [42 * mm, 64 * mm, 68 * mm]
            elif n_cols == 4:
                col_ws = [24 * mm, 42 * mm, 54 * mm, 54 * mm]
            elif n_cols == 5:
                col_ws = [18 * mm, 36 * mm, 44 * mm, 44 * mm, 32 * mm]
            elif n_cols == 6:
                col_ws = [18 * mm, 24 * mm, 26 * mm, 16 * mm, 58 * mm, 32 * mm]
            else:
                col_ws = [total_w / n_cols] * n_cols
            tbl_rows = []
            for r_i, r in enumerate(val):
                st = STYLES["th"] if r_i == 0 else STYLES["td"]
                tbl_rows.append([Paragraph(esc(c), st) for c in r])
            tbl = Table(tbl_rows, colWidths=col_ws, repeatRows=1)
            tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#CBD5E1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.append(Spacer(1, 2 * mm))
            story.append(tbl)
            story.append(Spacer(1, 3 * mm))
        # Si on a encore des figures restantes vers la fin, on les insère avant le dernier bloc
        if figs and idx >= max(1, len(elements) // 2):
            insert_figs(1)

    insert_figs(None)

    doc_rl = SimpleDocTemplate(
        dst_pdf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        title=row["titre"],
        author="Equipe MaintiDoc (ESSADEQ-HOUDIR-JABER)",
    )
    doc_rl.build(
        story,
        canvasmaker=lambda *args, **kw: NumberedCanvas(*args, meta=meta_header, **kw),
    )


def build_scan_pdf(scan_img_path, dst_pdf):
    """Crée un PDF scanné purement image (0 caractère de texte extractible) pour forcer l'OCR local."""
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)  # A4 points
    page.insert_image(page.rect, filename=scan_img_path)
    doc.save(dst_pdf, garbage=4, deflate=True)
    doc.close()


def main():
    with open(INV_PATH, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
        fieldnames = list(rows[0].keys())

    tmp_dir = os.path.join(ROOT, ".tmp_pdfs")
    os.makedirs(tmp_dir, exist_ok=True)

    # Copier d'abord les originaux pour lecture propre sans écraser en cours de lecture
    built_count = 0
    for row in rows:
        rel = row["fichier"]
        src_path = os.path.join(CORPUS_DIR, rel)
        if row["format"] == "image":
            continue
        tmp_src = os.path.join(tmp_dir, os.path.basename(rel))
        with open(src_path, "rb") as fs, open(tmp_src, "wb") as fd:
            fd.write(fs.read())

        doc_id = row["document_id"]
        if doc_id in SCANS_MAP:
            scan_img = os.path.join(ASSETS_DIR, SCANS_MAP[doc_id])
            build_scan_pdf(scan_img, src_path)
        else:
            build_text_pdf(row, tmp_src, src_path)
        built_count += 1

        # Vérification PyMuPDF et mise à jour exacte de nb_pages et elements_visuels
        d = pymupdf.open(src_path)
        row["nb_pages"] = str(len(d))
        if doc_id in SCANS_MAP:
            assert sum(len(pg.get_text().strip()) for pg in d) == 0, f"{doc_id} ne doit pas contenir de couche texte!"
            row["elements_visuels"] = "page_scannee p.1"
        else:
            vis = []
            for p_i, pg in enumerate(d, start=1):
                imgs = pg.get_images(full=True)
                if imgs:
                    for j in range(1, len(imgs) + 1):
                        vis.append(f"fig {j} p.{p_i}")
                # Vérifier tableaux sur la page
                if "Tableau" in pg.get_text() or (p_i >= 2 and len(pg.find_tables().tables) > 0):
                    vis.append(f"tableau p.{p_i}")
            # Dedupliquer en préservant l'ordre
            seen = set()
            vis_clean = [x for x in vis if not (x in seen or seen.add(x))]
            row["elements_visuels"] = " ; ".join(vis_clean) if vis_clean else "aucun"
        row["verifie_par"] = "Z. Houdir / A. Essadeq / B. Jaber"
        d.close()

    # Réécrire inventaire.csv proprement en UTF-8
    with open(INV_PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    # Nettoyer .tmp_pdfs
    for fn in os.listdir(tmp_dir):
        os.remove(os.path.join(tmp_dir, fn))
    os.rmdir(tmp_dir)
    print(f"Rebuilt {built_count} PDFs cleanly and synchronized inventaire.csv ({len(rows)} rows).")


if __name__ == "__main__":
    main()
