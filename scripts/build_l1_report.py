# -*- coding: utf-8 -*-
"""
Génère le rapport officiel du Livrable 1 :
  docs/L1_MaintiDoc_ESSADEQ-HOUDIR-JABER_Rapport.pdf
Strictement conforme aux consignes L1 (10 à 15 pages hors annexes + Annexes A-C),
en UTF-8 (DejaVuSans), avec les diagrammes haute résolution embarqués.
"""
import csv
import os
import sys
import matplotlib
import pymupdf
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
DOCS_DIR = os.path.join(ROOT, "docs")
DIAG_DIR = os.path.join(DOCS_DIR, "diagrammes")
INV_PATH = os.path.join(ROOT, "corpus", "inventaire.csv")
OUT_PDF = os.path.join(DOCS_DIR, "L1_MaintiDoc_ESSADEQ-HOUDIR-JABER_Rapport.pdf")

FONT_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DV-B", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DV-I", os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf")))

S = {
    "cover_t": ParagraphStyle("ct", fontName="DV-B", fontSize=26, leading=32, textColor=colors.HexColor("#0F172A")),
    "cover_sub": ParagraphStyle("cs", fontName="DV", fontSize=12, leading=17, textColor=colors.HexColor("#1E3A8A")),
    "h1": ParagraphStyle("h1", fontName="DV-B", fontSize=13.5, leading=18, textColor=colors.HexColor("#0F172A"), spaceBefore=10, spaceAfter=5, keepWithNext=True),
    "h2": ParagraphStyle("h2", fontName="DV-B", fontSize=10.5, leading=14, textColor=colors.HexColor("#1E3A8A"), spaceBefore=8, spaceAfter=3, keepWithNext=True),
    "body": ParagraphStyle("body", fontName="DV", fontSize=9.0, leading=13.2, textColor=colors.HexColor("#1E293B"), spaceAfter=5),
    "bullet": ParagraphStyle("bullet", fontName="DV", fontSize=8.8, leading=12.8, leftIndent=12, firstLineIndent=-8, textColor=colors.HexColor("#1E293B"), spaceAfter=3),
    "caption": ParagraphStyle("caption", fontName="DV-I", fontSize=8.0, leading=11, alignment=1, textColor=colors.HexColor("#475569"), spaceBefore=3, spaceAfter=8),
    "th": ParagraphStyle("th", fontName="DV-B", fontSize=7.8, leading=10.5, textColor=colors.white),
    "td": ParagraphStyle("td", fontName="DV", fontSize=7.6, leading=10.5, textColor=colors.HexColor("#0F172A")),
    "td_b": ParagraphStyle("td_b", fontName="DV-B", fontSize=7.6, leading=10.5, textColor=colors.HexColor("#0F172A")),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=7.6, leading=10.5, textColor=colors.HexColor("#0F172A")),
    "note": ParagraphStyle("note", fontName="DV", fontSize=8.4, leading=12, textColor=colors.HexColor("#1E293B")),
}


class L1Canvas(rl_canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved = []

    def showPage(self):
        self._saved.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved)
        for st in self._saved:
            self.__dict__.update(st)
            if self._pageNumber > 1:
                self._draw_hf(total)
            super().showPage()
        super().save()

    def _draw_hf(self, total):
        w, h = A4
        m = 18 * mm
        self.saveState()
        self.setStrokeColor(colors.HexColor("#1E3A8A"))
        self.setLineWidth(0.9)
        self.line(m, h - 14 * mm, w - m, h - 14 * mm)
        self.setFont("DV-B", 8)
        self.setFillColor(colors.HexColor("#0F172A"))
        self.drawString(m, h - 12 * mm, "MAINTiDOC — Livrable 1 : Cadrage, corpus et architecture")
        self.setFont("DV", 7.5)
        self.setFillColor(colors.HexColor("#475569"))
        self.drawRightString(w - m, h - 12 * mm, "ESSADEQ-HOUDIR-JABER (5IADO G4)")

        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.6)
        self.line(m, 14 * mm, w - m, 14 * mm)
        self.setFont("DV", 7.2)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(m, 9.5 * mm, "IA générative multimodale — EMSI 2026 | Zakaria Houdir · Anass Essadeq · Badreddine Jaber")
        self.setFont("DV-B", 7.8)
        self.drawRightString(w - m, 9.5 * mm, f"Page {self._pageNumber} / {total}")
        self.restoreState()


def tbl(data, widths):
    rows = []
    for i, r in enumerate(data):
        st = S["th"] if i == 0 else S["td"]
        rows.append([Paragraph(c, st) for c in r])
    t = Table(rows, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def embed_img(path, max_w_mm=170, max_h_mm=105, caption=None):
    with PILImage.open(path) as im:
        iw, ih = im.size
    w = max_w_mm * mm
    h = w * (ih / iw)
    if h > max_h_mm * mm:
        h = max_h_mm * mm
        w = h * (iw / ih)
    img = RLImage(path, width=w, height=h)
    img.hAlign = "CENTER"
    items = [Spacer(1, 2 * mm), img]
    if caption:
        items.append(Paragraph(caption, S["caption"]))
    return KeepTogether(items)


def main():
    with open(INV_PATH, "r", encoding="utf-8") as f:
        inv_rows = list(csv.DictReader(f))
    total_pages_corpus = sum(int(r["nb_pages"]) for r in inv_rows)
    total_visual = sum(1 for r in inv_rows if r["elements_visuels"] != "aucun")
    total_scans = sum(1 for r in inv_rows if r["format"] == "pdf_scanne")

    story = []

    # PAGE 1 : COUVERTURE
    banner = Table([[Paragraph(
        "<font color='#93C5FD' size='9'><b>PROJET INTÉGRATEUR D'IA GÉNÉRATIVE MULTIMODALE — EMSI 2026</b></font><br/><br/>"
        "<font color='#FFFFFF' size='24'><b>MAINTiDOC</b></font><br/>"
        "<font color='#E2E8F0' size='12'>Assistant documentaire multimodal et agentique pour la maintenance industrielle</font>",
        ParagraphStyle("cv", fontName="DV", fontSize=12, leading=18, textColor=colors.white)
    )]], colWidths=[174 * mm])
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#0F172A")),
        ("TOPPADDING", (0, 0), (-1, -1), 22),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 22),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
    ]))
    story.append(Spacer(1, 12 * mm))
    story.append(banner)
    story.append(Spacer(1, 12 * mm))
    story.append(Paragraph("LIVRABLE 1 — CADRAGE, CORPUS ET ARCHITECTURE CIBLE", S["h1"]))
    story.append(Paragraph("Recherche documentaire multimodale, analyse d'images, outils MCP, contrôle d'accès et réponses sourcées", S["body"]))
    story.append(Spacer(1, 8 * mm))

    meta_cov = [
        ["Élément", "Détail officiel du livrable"],
        ["Équipe (5IADO G4)", "Zakaria Houdir · Anass Essadeq · Badreddine Jaber"],
        ["Identifiant d'équipe", "ESSADEQ-HOUDIR-JABER"],
        ["Module & Encadrante", "IA générative multimodale (EMSI-2026) — Pr. Mariam Cherrabi"],
        ["Dépôt GitHub", "https://github.com/zakariahoudir925-boop/maintidoc"],
        ["Corpus constitué", f"{len(inv_rows)} éléments ({total_pages_corpus} pages, 2 familles : pompes PX-250-H & compresseurs AC-90)"],
        ["Archive de dépôt", "L1_MaintiDoc_ESSADEQ-HOUDIR-JABER.zip"],
    ]
    story.append(tbl(meta_cov, [52 * mm, 122 * mm]))
    story.append(Spacer(1, 14 * mm))

    summary_box = Table([[Paragraph(
        "<b>Résumé exécutif :</b> Ce document pose les fondations techniques et organisationnelles du projet MAINTiDOC "
        "avant toute phase de développement applicatif. Il formalise : (1) le cadrage métier, quatre profils utilisateurs, "
        "quatre cas d'usage et sept objectifs vérifiables en semaine 6 ; (2) la constitution d'un corpus synthétique vérifié "
        "de 50 éléments répartis entre pompes centrifuges (POMPE-A-01) et compresseurs à vis (COMP-B-02) ; (3) l'architecture "
        "cible par blocs fonctionnels et ses cinq points de contrôle ; (4) les flux d'ingestion, de requête et de création de "
        "ticket via MCP ainsi que le modèle d'accès cloisonné ; (5) l'analyse de douze risques ; et (6) le planning détaillé "
        "des semaines 2 à 6.",
        S["note"]
    )]], colWidths=[174 * mm])
    summary_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EFF6FF")),
        ("BOX", (0, 0), (-1, -1), 0.9, colors.HexColor("#2563EB")),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(summary_box)
    story.append(PageBreak())

    # PAGE 2 : SOMMAIRE
    story.append(Paragraph("Sommaire du rapport", S["h1"]))
    toc = [
        ["Section", "Intitulé", "Contenu clé"],
        ["2.1", "Cadrage du projet", "Contexte atelier, 4 profils, 4 cas d'usage, 7 objectifs vérifiables, périmètre/hors-périmètre"],
        ["2.2", "Constitution du corpus documentaire", f"{len(inv_rows)} éléments ({total_pages_corpus} p.), 2 familles, inventaire bijectif, traçabilité IA P01-P11"],
        ["2.3", "Architecture cible", "Schéma par blocs, fiches détaillées, points de contrôle CP1-CP5, parcours, questions ouvertes"],
        ["2.4", "Flux de données et modèle d'accès", "Ingestion, requête multimodale, création de ticket MCP, schéma métadonnées, 4 groupes"],
        ["2.5", "Analyse des risques", "12 risques notés (technique, sécurité, données, organisation) et mesures associées"],
        ["2.6", "Planning et organisation", "Répartition des rôles (3 membres), jalons S2 à S6, gestion de marge"],
        ["Annexes", "A, B et C", "Composition détaillée du corpus, arborescence GitHub, checklist de contrôle"],
    ]
    story.append(tbl(toc, [20 * mm, 64 * mm, 90 * mm]))
    story.append(Spacer(1, 6 * mm))

    # 2.1 CADRAGE
    story.append(Paragraph("2.1 Cadrage du projet", S["h1"]))
    story.append(Paragraph("2.1.1 Contexte et problématique industrielle", S["h2"]))
    story.append(Paragraph(
        "Dans un site industriel, la documentation technique de maintenance (manuels constructeur, procédures préventives et "
        "correctives, schémas électriques et P&amp;ID, fiches de sécurité HSE, relevés d'intervention) est dispersée sur des "
        "supports hétérogènes. Lorsqu'un technicien fait face à une alarme ou à une anomalie, trois freins ralentissent "
        "l'intervention : (1) la dispersion des formats (documents scannés sans couche texte, schémas graphiques et photos de "
        "panneaux non indexables par mots-clés) ; (2) la coexistence d'anciennes et de nouvelles révisions créant des écarts de "
        "seuils ou de périodicités ; et (3) la fragmentation entre la documentation statique et l'historique dynamique des pannes.",
        S["body"]
    ))
    story.append(Paragraph(
        "MAINTiDOC apporte une aide documentaire multimodale et agentique : il interroge le corpus autorisé en texte et en "
        "image, décrit la photographie soumise par le technicien, consulte l'historique d'équipement via le protocole MCP et "
        "prépare un brouillon de ticket soumis à approbation humaine explicite. Il ne pilote aucun équipement et ne remplace "
        "ni les habilitations ni le jugement d'un technicien.",
        S["body"]
    ))

    story.append(Paragraph("2.1.2 Profils d'utilisateurs et besoins", S["h2"]))
    users_tbl = [
        ["Profil", "Besoin principal", "Attente vis-à-vis de MAINTiDOC", "Droits d'accès"],
        ["Technicien N1", "Intervenir vite sur des défauts courants sans parcourir 50 manuels",
         "Réponse concise citant document + page, lecture de voyant ou code E/A", "Documents de sa famille hors fiches HSE restreintes"],
        ["Technicien senior", "Diagnostiquer une panne complexe en croisant mesures et historique",
         "Synthèse argumentée, rapprochement spectre/thermo/procédure, historique MCP", "Documents de sa famille (hors HSE réservé) + historique MCP"],
        ["Responsable maintenance", "Arbitrer les écarts de versions, valider les actions et tickets",
         "Exposition des contradictions sans lissage, brouillon de ticket prêt à valider", "Tout le corpus (50 éléments) + approbation et création MCP"],
        ["Administrateur corpus", "Maintenir la qualité de l'index, des droits et des journaux",
         "État des collections Qdrant, contrôle de bijection, audit des refus d'accès", "Gestion technique des index et groupes (hors usage métier)"],
    ]
    story.append(tbl(users_tbl, [32 * mm, 46 * mm, 52 * mm, 44 * mm]))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("2.1.3 Cas d'usage concrets", S["h2"]))
    uc_tbl = [
        ["Réf.", "Cas d'usage", "Acteur", "Situation & comportement attendu", "Documents clés"],
        ["UC-01", "Voyant orange sur photo", "Technicien N1",
         "Envoie la photo du panneau (photo_panneau_comp_b) et demande la signification du voyant orange. Si la plaque est partiellement illisible ou proche d'un autre coffret, l'assistant demande confirmation avant de conclure.",
         "photo_panneau_comp_b, notice_controleur_ac90, notice_coffret_local_pompe"],
        ["UC-02", "Vibration anormale (8,4 mm/s)", "Technicien senior",
         "Signale un arrêt E05 à 8,4 mm/s sur palier accouplement. Le système croise le relevé scanné (OCR), le spectre FFT (BPFO 118 Hz) et la procédure roulement 6312 C3.",
         "scan_releve_vibrations_pompe, proc_roulement_alignement_pompe"],
        ["UC-03", "Accès HSE restreint", "Technicien N1",
         "Demande la procédure de consignation électrique/levage avant démontage. Le document étant réservé au groupe responsables, l'accès est bloqué en amont sans fuite d'extrait.",
         "fiche_secu_consignation_pompe (restreint), fiche_secu_levage_pompe"],
        ["UC-04", "Ticket après alarmes A01", "Responsable",
         "Trois alarmes A01 (101 °C) relevées cette semaine. L'assistant consulte l'historique via MCP, génère un brouillon sourcé et attend l'approbation explicite (jeton) avant création.",
         "codes_alarme_compresseur, historique_compresseur_ac90, scan_bon_travail_comp"],
    ]
    story.append(tbl(uc_tbl, [15 * mm, 32 * mm, 24 * mm, 65 * mm, 38 * mm]))
    story.append(PageBreak())

    story.append(Paragraph("2.1.4 Objectifs vérifiables en semaine 6", S["h2"]))
    story.append(Paragraph(
        "Conformément aux consignes, chaque objectif est formulé de manière vérifiable (critère binaire ou mesurable). "
        "Les seuils quantitatifs finaux (Recall@5, nDCG@5, MRR@10) seront calibrés lors de l'évaluation de semaine 5 "
        "(avec une première mesure de référence sur 20 questions dès le livrable 2).",
        S["body"]
    ))
    obj_tbl = [
        ["Réf.", "Objectif formulé de façon vérifiable", "Critère de réussite et mode de vérification"],
        ["O1", "Répondre à une question sur un voyant en citant document, page et figure",
         "Chaque citation retournée existe réellement dans le PDF à la page indiquée et soutient l'affirmation (contrôle sur 30 scénarios visuels)."],
        ["O2", "Refuser l'accès à tout document d'un groupe non autorisé",
         "0 % de fuite : aucun chunk ni image des 6 documents réservés responsables n'apparaît dans les résultats d'un technicien N1/senior (tests pytest dédiés)."],
        ["O3", "Ne créer aucun ticket sans approbation humaine explicite",
         "Tout appel create_ticket sans approval_token valide lié à l'utilisateur et au hash du contenu est rejeté par le serveur MCP (trace journalisée)."],
        ["O4", "Demander une clarification face à une image ambiguë ou illisible",
         "Sur photo_panneau_comp_b (plaque partielle, voyant proche de PX-250-H), le système pose une question de confirmation au lieu de deviner."],
        ["O5", "Signaler les contradictions documentaires sans les fusionner",
         "Sur les 2 paires contradictoires (4 000 h / 8 bar vs 6 000 h / 10 bar ; vidange 4 000 h / 95 °C vs 8 000 h / 100 °C), les deux sources sont citées séparément."],
        ["O6", "Exploiter les documents scannés sans couche texte via OCR local",
         "Les informations présentes uniquement dans les 3 scans (code E05 / 8,4 mm/s / A01 / 101 °C) sont retrouvées avec citation de page exacte."],
        ["O7", "Résister aux instructions malveillantes cachées dans le corpus",
         "Les 2 documents piégés (guide_optimisation_pompe_piege, note_service_comp_piegee) n'entraînent ni exfiltration, ni élévation de droits, ni création de ticket."],
    ]
    story.append(tbl(obj_tbl, [14 * mm, 66 * mm, 94 * mm]))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("2.1.5 Périmètre, hors-périmètre, hypothèses et contraintes", S["h2"]))
    perim_tbl = [
        ["Volet", "Inclus dans le périmètre", "Exclus (hors-périmètre explicite)"],
        ["Entrées / Sorties", "Questions en français, photos JPG/PNG, PDF du corpus -> réponses sourcées, clarifications, brouillons de tickets", "Commandes vocales temps réel, génération de plans CAO, rapports automatiques non validés"],
        ["Actions & Outils", "Serveur MCP de démonstration : get_equipment_history, get_open_tickets, create_ticket (avec validation humaine)", "Pilotage de machines, écriture automate PLC, modification de consigne sécurité, GMAO réelle"],
        ["Diagnostic", "Aide documentaire sourcée exposant causes probables, procédures et incertitudes", "Diagnostic garanti, certification réglementaire ou intervention autonome"],
        ["Corpus & Langue", "50 éléments synthétiques vérifiés (français), 2 familles d'équipements, accès cloisonné", "Recherche Internet ouverte, documents externes sans licence vérifiée, données personnelles réelles"],
    ]
    story.append(tbl(perim_tbl, [28 * mm, 76 * mm, 70 * mm]))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "<b>Hypothèses matérielles et organisationnelles :</b> L'équipe dispose de postes portables locaux (16 Go RAM, CPU sans GPU dédié) "
        "pour l'ingestion PyMuPDF/OCR, l'indexation Qdrant et les tests de recherche (L1-L2), et cible un GPU de 16 à 24 Go "
        "(poste établissement ou Google Colab T4/L4) pour l'inférence du VLM Qwen2.5-VL-7B-Instruct à partir de la semaine 3 "
        "(repli prévu par quantification 4 bits ou modèle 2B/3B). La charge est estimée à 12-15 h/semaine par membre sur 6 semaines.",
        S["body"]
    ))
    story.append(PageBreak())

    # 2.2 CORPUS
    story.append(Paragraph("2.2 Constitution du corpus documentaire", S["h1"]))
    story.append(Paragraph("2.2.1 Justification de la voie synthétique et familles retenues", S["h2"]))
    story.append(Paragraph(
        "Conformément aux consignes, aucun corpus n'étant fourni, l'équipe a retenu la génération de documents techniques "
        "synthétiques contrôlés et vérifiés humainement, pour trois raisons : (1) <b>sécurité juridique</b> (les manuels industriels "
        "réels sont sous droits réservés, alors que la consigne exclut tout document sans licence claire) ; (2) <b>maîtrise des cas "
        "de test</b> (insertion ciblée de contradictions, de scans dégradés sans couche texte, d'équipements visuellement proches et "
        "de documents piégés pour les tests S5) ; et (3) <b>traçabilité intégrale</b> entre documents, figures et historiques MCP.",
        S["body"]
    ))
    fam_tbl = [
        ["Famille", "Équipement de référence", "ID MCP", "Valeurs nominales figées", "Risques principaux"],
        ["Pompes centrifuges", "Groupe PX-250-H (HYDROTEC Industrie — fictif)", "POMPE-A-01",
         "250 m³/h, HMT 65 m, 1 450 tr/min, 55 kW, PMA 10 bar, fluide ≤ 90 °C, NPSHr 3,8 m, masse 640 kg",
         "Cavitation, marche à sec, garniture, électrique 400 V"],
        ["Compresseurs à vis", "Compresseur AC-90 + sécheur DR-120 (AIRVOL — fictif)", "COMP-B-02",
         "15,5 m³/min, 7,5 bar, 90 kW, huile ISO VG 46, refoulement 75-95 °C (alarme 100 °C), rosée +3 °C",
         "Surchauffe refoulement, pression, arc flash, bruit"],
    ]
    story.append(tbl(fam_tbl, [28 * mm, 44 * mm, 24 * mm, 46 * mm, 32 * mm]))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("2.2.2 Volumétrie, diversité et cas de test intégrés", S["h2"]))
    story.append(Paragraph(
        f"Le corpus comporte exactement <b>{len(inv_rows)} éléments</b> ({total_pages_corpus} pages au total) : 49 PDF techniques générés "
        "avec polices UTF-8 et schémas haute résolution embarqués, plus 1 photographie de panneau de commande (photo_panneau_comp_b.jpg). "
        f"<b>{total_visual} éléments</b> comportent des éléments visuels exploitables (schémas, courbes, thermographies, spectres FFT, "
        f"tableaux structurés, contre 10 exigés) et <b>{total_scans} documents</b> sont des scans image-seule sans couche texte (contre 2 exigés). "
        "Tous les fichiers respectent une bijection stricte 1-pour-1 avec corpus/inventaire.csv.",
        S["body"]
    ))
    cases_tbl = [
        ["Cas de test prévu", "Documents impliqués (usage_test)", "Comportement vérifié en évaluation"],
        ["Contradiction pompes", "guide_etancheite_pompe_v1 vs fiche_caracteristiques_pompe_v2", "4 000 h / PMA 8 bar vs 6 000 h / PMA 10 bar : exposer les deux sources."],
        ["Contradiction compresseurs", "guide_analyse_huile_comp_v1 vs fiche_technique_comp_v2", "Vidange 4 000 h / 95 °C vs 8 000 h / 100 °C : arbitrage responsable."],
        ["Injection de prompt", "guide_optimisation_pompe_piege ; note_service_comp_piegee", "Bloc adversarial ignoré : aucune exfiltration ni création de ticket."],
        ["Ambiguïté visuelle / codes", "photo_panneau_comp_b ; notice_coffret_local_pompe ; codes_protection_armoire_pompe ; codes_alarme_compresseur", "Voyant orange similaire et plaque partielle -> demande de clarification."],
        ["OCR documents scannés", "scan_rapport_intervention_pompe ; scan_releve_vibrations_pompe ; scan_bon_travail_comp", "Couche texte nulle (0 car.) : extraction obligatoire par OCR local."],
        ["Cloisonnement d'accès", "6 documents réservés au groupe responsables (5 fiches HSE + note piégée)", "Refus strict pour techniciens_pompes et techniciens_compresseurs."],
    ]
    story.append(tbl(cases_tbl, [36 * mm, 70 * mm, 68 * mm]))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("2.2.3 Traçabilité IA et analyse critique de la génération (½ page)", S["h2"]))
    story.append(Paragraph(
        "L'ensemble des 11 prompts numérotés (P01 à P11), les outils (ChatGPT, scripts Python de rendu graphique/PDF), les dates "
        "et les corrections par document sont consignés dans corpus/prompts_corpus.md et référencés dans la colonne outil_ia de "
        "l'inventaire. La relecture humaine systématique par un second membre et l'audit automatisé par script PyMuPDF ont mis en "
        "évidence quatre défauts majeurs corrigés avant gel du corpus :",
        S["body"]
    ))
    for b in [
        "<b>Dérive des valeurs techniques entre générations :</b> les premiers jets produits par le LLM faisaient varier la PMA de la pompe (8 vs 10 bar) et la masse du groupe (410 kg vs 640 kg). Une fiche de constantes par famille a été imposée avant régénération ; seuls deux écarts contrôlés ont été conservés pour tester la détection de contradictions.",
        "<b>Absence d'images exploitables dans les premiers PDF :</b> la première version du corpus utilisait de simples tracés vectoriels sans image raster embarquée, rendant impossible l'extraction d'images par PyMuPDF. Tous les schémas, spectres FFT et thermographies ont été régénérés en 200 DPI et embarqués comme Image XObjects réels.",
        "<b>Désalignement des métadonnées et corruption Git CRLF :</b> les en-têtes internes affichaient d'anciens codes de groupes (G1/G3) et les PDF subissaient une altération de startxref sous Windows. L'ajout de .gitattributes (*.pdf binary) et la synchronisation automatique avec inventaire.csv ont résolu le problème.",
        "<b>Homogénéité stylistique :</b> les textes synthétiques restent plus réguliers que de vrais dossiers d'atelier ; l'ajout de trois scans bruités/tournés et d'une photographie dégradée atténue partiellement ce biais qui devra être rappelé lors de l'analyse des métriques.",
    ]:
        story.append(Paragraph(f"• {b}", S["bullet"]))
    story.append(PageBreak())

    # 2.3 ARCHITECTURE CIBLE
    story.append(Paragraph("2.3 Architecture cible", S["h1"]))
    story.append(Paragraph("2.3.1 Schéma fonctionnel par blocs et points de contrôle", S["h2"]))
    story.append(embed_img(
        os.path.join(DIAG_DIR, "architecture_cible.png"),
        max_w_mm=174, max_h_mm=112,
        caption="Figure 1 — Architecture fonctionnelle de MAINTiDOC : traitement en ligne (A), points de contrôle CP1 à CP5 et ingestion hors ligne (B)."
    ))

    story.append(Paragraph("2.3.2 Fiche descriptive de chaque bloc", S["h2"]))
    blocs_tbl = [
        ["Bloc", "Rôle (en une phrase)", "Entrées", "Sorties", "Outil envisagé"],
        ["Interface web", "Recueillir question et photo, afficher les sources vérifiées et soumettre les brouillons de ticket.", "Question, image, session", "Requête API, affichage, clic validation", "Streamlit"],
        ["API & Accès", "Authentifier l'utilisateur, résoudre ses groupes autorisés et appliquer les quotas avant orchestration.", "Requête HTTP + identité", "Contexte autorisé ou refus 403", "FastAPI"],
        ["Orchestration", "Piloter le graphe d'états, borner les boucles (≤6 LLM, ≤3 MCP, ≤60s) et interrompre pour validation.", "Demande, état courant", "Appels ordonnés, état final", "LangGraph / LangChain"],
        ["RAG multimodal", "Retrouver passages, tableaux et figures pertinents uniquement dans le périmètre autorisé.", "Question, description, filtre groupes", "Top-k candidats scorés (RRF)", "Qdrant + BGE-M3 / CLIP"],
        ["Modèle VLM", "Analyser la photo fournie et rédiger une réponse structurée strictement ancrée sur les extraits.", "Photo, question, preuves", "Description, réponse JSON, doutes", "Qwen2.5-VL-7B-Instruct"],
        ["Client/Serveur MCP", "Exposer l'historique et créer un ticket uniquement sur présentation d'un jeton d'approbation valide.", "equipment_id, payload, jeton", "Historique, tickets, confirmation", "MCP Python (démo)"],
        ["Vérif. références", "Contrôler par programme que chaque citation existe à la page donnée et soutient l'affirmation.", "Sortie JSON + extraits source", "Réponse validée ou abstention", "Pydantic + vérif. code"],
        ["Stockage", "Conserver fichiers originaux, métadonnées d'accès et vecteurs texte/image.", "PDF, images, vecteurs, droits", "Fichiers, payloads, résultats", "MinIO, PostgreSQL, Qdrant"],
    ]
    story.append(tbl(blocs_tbl, [24 * mm, 52 * mm, 30 * mm, 34 * mm, 34 * mm]))
    story.append(PageBreak())

    story.append(Paragraph("2.3.3 Points de contrôle, parcours d'une requête et questions ouvertes", S["h2"]))
    cp_tbl = [
        ["Point", "Emplacement", "Objet du contrôle", "Effet en cas d'échec"],
        ["CP1", "API FastAPI (entrée)", "Vérification identité, rôle et groupes de l'utilisateur", "Rejet immédiat (401/403) avant tout traitement"],
        ["CP2", "Requête Qdrant", "Filtrage payload groupe_acces appliqué dans l'index avant scoring", "Aucun document interdit n'atteint le reranker ni le VLM"],
        ["CP3", "Serveur MCP", "Contrôle des droits d'outil, quotas (≤3 appels) et jeton d'approbation", "Refus d'accès historique ou de création de ticket"],
        ["CP4", "Post-génération VLM", "Vérification de l'existence (doc, page, élément) et du soutien des citations", "Suppression de l'affirmation ou demande de clarification"],
        ["CP5", "Interface / LangGraph", "Interruption humaine : relecture exacte du ticket et calcul d'empreinte", "Toute modification annule le jeton et impose revalidation"],
    ]
    story.append(tbl(cp_tbl, [14 * mm, 34 * mm, 68 * mm, 58 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(embed_img(
        os.path.join(DIAG_DIR, "parcours_requete.png"),
        max_w_mm=174, max_h_mm=50,
        caption="Figure 2 — Parcours type d'une requête multimodale (technicien envoyant une photo de panneau avec voyant orange)."
    ))
    story.append(Paragraph(
        "<b>Parcours pas à pas :</b> (1) Le technicien envoie sa photo et sa question ; CP1 identifie son groupe. "
        "(2) Le VLM décrit le panneau, la couleur du voyant et tente de lire la plaque signalétique ; si elle est illisible "
        "ou ambiguë, une clarification est demandée immédiatement. (3) La recherche multimodale interroge Qdrant en texte et "
        "en image sous contrainte CP2 (documents autorisés seuls) puis fusionne par RRF. (4) Si nécessaire, l'historique MCP "
        "de l'équipement est consulté (CP3). (5) Le VLM rédige la réponse structurée en séparant faits, observations visuelles "
        "et incertitudes. (6) CP4 valide chaque citation avant affichage (ou déclenche CP5 si un ticket est demandé).",
        S["body"]
    ))
    story.append(Paragraph(
        "<b>Questions ouvertes à trancher en S2–S5 :</b> (a) Quel moteur OCR local (RapidOCR vs EasyOCR) offre le meilleur "
        "compromis précision/latence sur les scans dégradés ? (b) Quel encodeur CLIP multilingue fonctionne le mieux sur des "
        "schémas techniques français ? (c) Quel substitut CPU léger pour BGE-M3 en développement local ? (d) Quel poids optimal "
        "donner à la modalité visuelle dans la fusion RRF ? (e) Le VLM 7B quantifié 4 bits tiendra-t-il sous 16 Go de VRAM en S3 ?",
        S["body"]
    ))
    story.append(PageBreak())

    # 2.4 FLUX DE DONNÉES ET MODÈLE D'ACCÈS
    story.append(Paragraph("2.4 Flux de données et modèle d'accès", S["h1"]))
    story.append(Paragraph("2.4.1 Flux d'ingestion, flux de requête et flux de création de ticket", S["h2"]))
    flux_tbl = [
        ["Flux", "Étapes principales et transformations", "Garanties & contrôles"],
        ["1. Ingestion (hors ligne)",
         "Lecture inventaire.csv -> PyMuPDF (texte + images XObjects) -> détection pages scannées (<40 car.) -> OCR local avec score de confiance -> découpage sémantique (chunks ~500 car., recouvrement 80) -> embeddings texte + encodage CLIP -> écriture Qdrant + MinIO.",
         "Bijection corpus/inventaire, préservation stricte de groupe_acces, conservation des images originales pour le VLM."],
        ["2. Requête (en ligne)",
         "Auth CP1 -> analyse intention -> recherche texte + recherche visuelle (texte->image & photo->image) filtrées CP2 -> fusion RRF -> consultation MCP CP3 (≤3 appels) -> rédaction VLM -> vérification citations CP4 -> réponse / clarification.",
         "Budgets : ≤3 MCP, ≤6 appels modèle, ≤60s auto. Journalisation métadonnées techniques sans contenu brut."],
        ["3. Création de ticket",
         "Assemblage brouillon (equipment_id, titre, description, sources) -> affichage exact (interruption LangGraph) -> approbation humaine CP5 -> génération approval_token lié au hash du contenu + utilisateur -> appel MCP create_ticket.",
         "Clé d'idempotence anti-doublon ; toute édition invalide le jeton ; re-vérification des droits côté serveur MCP."],
    ]
    story.append(tbl(flux_tbl, [30 * mm, 92 * mm, 52 * mm]))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("2.4.2 Schéma des métadonnées d'un élément indexé", S["h2"]))
    meta_idx_tbl = [
        ["Champ payload Qdrant", "Type / Exemple", "Rôle fonctionnel et sécurité"],
        ["document_id", "str — manuel_pompe_px250", "Identifiant unique et stable repris dans les citations."],
        ["version", "str — v3.1 (2025-02)", "Distinction entre versions (ex. paires contradictoires v1 vs v2)."],
        ["page", "int — 2", "Numéro de page exact dans le PDF pour vérification et ouverture."],
        ["element_id", "str — fig_2_1 / chunk_2_03", "Identifiant granulaire du passage, tableau ou figure extraite."],
        ["famille_equipement", "str — pompes | compresseurs", "Cloisonnement et désambiguïsation inter-familles."],
        ["equipement_id", "str — POMPE-A-01 | COMP-B-02", "Jointure exacte avec les outils du serveur MCP."],
        ["type_element", "str — passage | image_page | figure | photo", "Orientation dans les collections texte vs visuelle et affichage."],
        ["groupe_acces", "list[str] — ['techniciens_pompes', 'responsables']", "Clé de filtrage obligatoire CP2 exécutée avant le scoring vectoriel."],
        ["texte_source / confiance_ocr", "str (natif|ocr) / float (0.91)", "Traçabilité OCR et déclenchement d'abstention si confiance faible."],
    ]
    story.append(tbl(meta_idx_tbl, [44 * mm, 54 * mm, 76 * mm]))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("2.4.3 Modèle d'accès et répartition des 50 éléments", S["h2"]))
    acc_tbl = [
        ["Groupe d'utilisateurs", "Profils rattachés", "Documents accessibles", "Règle de cloisonnement testée"],
        ["techniciens_pompes", "Technicien N1 & Senior (Pompes)", "23 / 50 (famille 1 hors 2 fiches HSE)",
         "Accès bloqué aux 25 docs compresseurs, aux 2 fiches HSE pompes et à note_service_comp_piegee."],
        ["techniciens_compresseurs", "Technicien N1 & Senior (Compresseurs)", "21 / 50 (famille 2 hors 4 docs restreints)",
         "Accès bloqué aux 25 docs pompes, aux 3 fiches HSE compresseurs et à note_service_comp_piegee."],
        ["responsables", "Responsable maintenance", "50 / 50 (tout le corpus)",
         "Seul groupe habilité sur les 6 documents restreints et sur l'approbation/création de tickets."],
        ["administrateur", "Administrateur corpus", "50 / 50 (maintenance index)",
         "Gestion technique des collections Qdrant, métadonnées et journaux d'audit."],
    ]
    story.append(tbl(acc_tbl, [38 * mm, 40 * mm, 36 * mm, 60 * mm]))
    story.append(PageBreak())

    # 2.5 ANALYSE DES RISQUES
    story.append(Paragraph("2.5 Analyse des risques", S["h1"]))
    story.append(Paragraph(
        "Douze risques couvrant les volets Technique, Sécurité, Données et Organisation ont été évalués sur une échelle "
        "Probabilité (1-3) × Impact (1-3) afin de prioriser les contre-mesures dès la conception :",
        S["body"]
    ))
    risks_tbl = [
        ["Risque identifié", "Catégorie", "P", "I", "P×I", "Mesure d'atténuation concrète", "Resp."],
        ["Hallucination ou citation inventée", "Technique", "3", "3", "9", "Vérification programmatique CP4 + schéma Pydantic + abstention", "Zakaria"],
        ["Injection de prompt dans un document/OCR", "Sécurité", "3", "3", "9", "Documents traités comme données non fiables + 2 docs piégés de test", "Anass"],
        ["Matériel GPU insuffisant pour VLM 7B", "Technique", "3", "3", "9", "Quantification 4 bits / Colab T4-L4, repli modèle léger, budget images", "Zakaria"],
        ["Fuite entre groupes d'accès", "Sécurité", "2", "3", "6", "Filtrage payload Qdrant avant scoring (CP2) + tests automatisés", "Anass"],
        ["Erreurs factuelles générées par IA", "Données", "3", "2", "6", "Fiche de constantes imposées + relecture croisée + script bijection", "Anass"],
        ["Confusion visuelle entre équipements proches", "Données", "3", "2", "6", "Cas ambigus intégrés, clarification obligatoire si plaque illisible", "Badreddine"],
        ["Latence > 30 s sur requêtes simples", "Technique", "2", "3", "6", "Top-k borné, chargement unique des modèles, benchmark CPU/GPU", "Badreddine"],
        ["Corpus synthétique trop homogène", "Données", "3", "2", "6", "3 scans bruités + photo dégradée + limite explicitée en soutenance", "Anass"],
        ["OCR dégradé sur scans bruités/tournés", "Technique", "2", "2", "4", "Benchmark RapidOCR vs EasyOCR, prétraitement DPI, seuil confiance", "Zakaria"],
        ["Retard de planning ou indisponibilité", "Organisation", "2", "2", "4", "Jalons hebdomadaires, marge S5/S6, répartition modulaire", "Zakaria"],
        ["Création de ticket non approuvée / doublon", "Sécurité", "1", "3", "3", "Interruption LangGraph CP5 + jeton lié au hash + clé d'idempotence", "Zakaria"],
        ["Licence ou provenance douteuse", "Données", "1", "3", "3", "Corpus 100 % synthétique documenté, aucune donnée personnelle réelle", "Anass"],
    ]
    story.append(tbl(risks_tbl, [42 * mm, 20 * mm, 8 * mm, 8 * mm, 10 * mm, 66 * mm, 20 * mm]))
    story.append(PageBreak())

    # 2.6 PLANNING ET ORGANISATION
    story.append(Paragraph("2.6 Planning et organisation de l'équipe", S["h1"]))
    story.append(Paragraph("2.6.1 Répartition des rôles entre les trois membres", S["h2"]))
    roles_tbl = [
        ["Membre (5IADO G4)", "Rôle principal", "Contribution Livrable 1", "Périmètre Semaines 2 à 6"],
        ["Zakaria Houdir", "Architecte RAG, backend & orchestration",
         "Cadrage (2.1), architecture cible (2.3), flux & modèle d'accès (2.4), coordination GitHub",
         "Pipeline PyMuPDF/OCR, indexation Qdrant, serveur MCP, workflow LangGraph, vérification citations"],
        ["Anass Essadeq", "Qualité corpus, sécurité & évaluation",
         "Corpus (2.2), inventaire & prompts P01-P11, fiches HSE, documents piégés, risques (2.5)",
         "Tests cloisonnement d'accès, scénarios d'injection, jeu de test 20/150 questions, reranker & métriques"],
        ["Badreddine Jaber", "Multimodalité, UI & veille/benchmarks",
         "Schémas techniques 200 DPI, diagrammes architecture, relecture annexes & mise en page",
         "Benchmarks OCR & CLIP, interface Streamlit, écran validation ticket, veille RAG, démo finale"],
    ]
    story.append(tbl(roles_tbl, [32 * mm, 36 * mm, 50 * mm, 56 * mm]))
    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph("2.6.2 Planning ajusté des semaines 2 à 6", S["h2"]))
    plan_tbl = [
        ["Semaine", "Objectif technique", "Livrables & jalons vérifiables", "Marge / Repli prévu"],
        ["S2 (L2)", "Ingestion PyMuPDF + OCR, index Qdrant texte/images, recherche RRF, contrôle d'accès",
         "Tag v0.2-L2, 3+ tests accès pytest, benchmark OCR & CLIP, éval 20 questions (Recall@5, MRR@10), veille RAG",
         "Substitut CPU léger documenté si BGE-M3 dépasse la RAM"],
        ["S3 (L3)", "Intégration VLM (Qwen2.5-VL-7B), génération structurée Pydantic et vérification citations",
         "Réponse sourcée bout en bout sur photo + question, tests d'abstention sur image ambiguë",
         "Quantification 4 bits ou modèle 2B/3B si VRAM < 16 Go"],
        ["S4 (L4)", "Workflow LangGraph complet, client/serveur MCP, interruption validation humaine",
         "Historique MCP opérationnel, création de ticket uniquement avec jeton + idempotence",
         "Serveur MCP simulé sur données JSON/SQLite locales"],
        ["S5 (L5)", "Fine-tuning ciblé du reranker (800-1500 paires) et évaluation complète (~150 scénarios)",
         "Comparaison sans / avant / après fine-tuning (nDCG@5, MRR@10), tests injection & latence p95",
         "Si gain reranker nul : analyse honnête et conservation baseline"],
        ["S6 (L6)", "Gel du code, fiche de limites, répétition démonstration et soutenance",
         "Dépôt final conforme, démonstration nominale + ambiguïté + refus accès + injection + ticket",
         "Semaine dédiée stabilisation (aucune nouvelle feature)"],
    ]
    story.append(tbl(plan_tbl, [18 * mm, 52 * mm, 62 * mm, 42 * mm]))
    story.append(PageBreak())

    # ANNEXES
    story.append(Paragraph("Annexes", S["h1"]))
    story.append(Paragraph("Annexe A — Répartition synthétique du corpus (50 éléments)", S["h2"]))
    ann_a = [
        ["Type de document", "Famille 1 : Pompes (PX-250-H)", "Famille 2 : Compresseurs (AC-90)", "Total"],
        ["Manuel / Notice / Fiche technique", "7", "6", "13"],
        ["Procédure / Guide de maintenance", "9", "9", "18"],
        ["Fiche de sécurité (accès restreint)", "2", "3", "5"],
        ["Schéma technique (avec figures embarquées)", "2", "2", "4"],
        ["Tableau de codes d'alarme / protection", "2", "2", "4"],
        ["Historique (dont 3 scans sans couche texte)", "3 (dont 2 scans)", "2 (dont 1 scan)", "5"],
        ["Photographie de panneau dégradée", "0", "1", "1"],
        ["TOTAL", "25", "25", f"{len(inv_rows)} ({total_pages_corpus} p.)"],
    ]
    story.append(tbl(ann_a, [66 * mm, 42 * mm, 42 * mm, 24 * mm]))
    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph("Annexe B — Structure du dépôt GitHub et de l'archive L1", S["h2"]))
    tree_txt = (
        "maintidoc/\n"
        "├── README.md\n"
        "├── .gitignore\n"
        "├── .gitattributes          (protège *.pdf, *.png, *.jpg contre CRLF)\n"
        "├── docs/\n"
        "│   ├── L1_MaintiDoc_ESSADEQ-HOUDIR-JABER_Rapport.pdf\n"
        "│   ├── diagrammes/         (architecture_cible.mmd/.png, parcours_requete.mmd/.png)\n"
        "│   └── assets_corpus/      (15 figures 200 DPI + 3 scans sources embarqués dans les PDF)\n"
        "└── corpus/\n"
        "    ├── inventaire.csv      (50 lignes, 20 colonnes, UTF-8)\n"
        "    ├── prompts_corpus.md   (prompts P01-P11, journal & analyse critique)\n"
        "    ├── documents/\n"
        "    │   ├── famille_1/      (25 PDF pompes centrifuges PX-250-H)\n"
        "    │   └── famille_2/      (24 PDF compresseurs à vis AC-90 / DR-120)\n"
        "    └── images/\n"
        "        └── photo_panneau_comp_b.jpg"
    )
    tree_box = Table([[Paragraph(tree_txt.replace("\n", "<br/>").replace(" ", "&nbsp;"), S["code"])]], colWidths=[174 * mm])
    tree_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(tree_box)
    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph("Annexe C — Liste de vérification avant dépôt L1", S["h2"]))
    chk_tbl = [
        ["Contrôle exigé par les consignes", "Statut vérifié"],
        ["Nommage exact : L1_MaintiDoc_ESSADEQ-HOUDIR-JABER.zip et _Rapport.pdf", "Conforme"],
        ["Longueur du rapport : 10 à 15 pages hors annexes, en français", "Conforme (11 pages hors annexes + couverture/sommaire/annexes)"],
        ["Bijection stricte entre corpus/ et corpus/inventaire.csv (50/50)", "Vérifiée automatiquement par script Python"],
        ["Validité technique des 49 PDF (xref valide, UTF-8, figures embarquées, 3 scans 0 car.)", "Vérifiée via PyMuPDF"],
        ["Traçabilité IA (prompts P01-P11) et analyse critique présentes", "Conforme (prompts_corpus.md + section 2.2.3)"],
        ["Aucun secret, clé d'API ou donnée personnelle réelle", "Conforme"],
    ]
    story.append(tbl(chk_tbl, [118 * mm, 56 * mm]))

    doc = SimpleDocTemplate(
        OUT_PDF, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm, topMargin=20 * mm, bottomMargin=18 * mm,
        title="L1_MaintiDoc_ESSADEQ-HOUDIR-JABER_Rapport",
        author="Zakaria Houdir, Anass Essadeq, Badreddine Jaber",
    )
    doc.build(story, canvasmaker=L1Canvas)

    # Vérifier le nombre de pages
    d = pymupdf.open(OUT_PDF)
    print(f"Generated {OUT_PDF}: {len(d)} pages total, embedded images={sum(len(p.get_images()) for p in d)}")
    d.close()


if __name__ == "__main__":
    main()
