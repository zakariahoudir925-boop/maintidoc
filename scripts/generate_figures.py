# -*- coding: utf-8 -*-
"""
Générateur des figures techniques haute résolution (200 DPI) pour le corpus MaintiDoc
et des diagrammes d'architecture du Livrable 1.
"""
import os
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(__file__), "..", ".mpl_cache"))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Wedge, Rectangle, Polygon

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSETS_DIR = os.path.join(ROOT, "docs", "assets_corpus")
DIAG_DIR = os.path.join(ROOT, "docs", "diagrammes")
os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(DIAG_DIR, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#334155"


def _header(ax, title, subtitle):
    ax.text(0.01, 0.97, title, transform=ax.transAxes, fontsize=12, fontweight="bold",
            color="#0F172A", va="top")
    ax.text(0.01, 0.925, subtitle, transform=ax.transAxes, fontsize=8.5,
            color="#475569", va="top")


def make_fig01_coupe_pompe():
    fig, ax = plt.subplots(figsize=(10, 6.2), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")
    _header(ax, "FIG. 1 — COUPE LONGITUDINALE GROUPE PX-250-H (POMPE-A-01)",
            "HYDROTEC Industrie — Corps fonte GS 400-18, roue CuSn10, garniture GM-PX250-01")

    # Volute / Corps de pompe
    volute = Circle((64, 30), 19, facecolor="#E2E8F0", edgecolor="#1E293B", lw=2.2)
    ax.add_patch(volute)
    # Refoulement vertical
    ax.add_patch(Rectangle((59, 43), 10, 7, facecolor="#CBD5E1", edgecolor="#1E293B", lw=2))
    ax.annotate("", xy=(64, 53.5), xytext=(64, 45),
                arrowprops=dict(arrowstyle="->", lw=2.5, color="#0284C7"))
    ax.text(70, 52.5, "REFOULEMENT DN 125\n(6,5 bar nom. / PMA 10 bar)", ha="left", va="center",
            fontsize=8.0, fontweight="bold", color="#0369A1")

    # Roue / Impulseur
    impeller = Circle((64, 30), 11, facecolor="#BFDBFE", edgecolor="#1D4ED8", lw=1.8)
    ax.add_patch(impeller)
    for ang in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        x1, y1 = 64 + 3.5 * np.cos(ang), 30 + 3.5 * np.sin(ang)
        x2, y2 = 64 + 10.2 * np.cos(ang + 0.35), 30 + 10.2 * np.sin(ang + 0.35)
        ax.plot([x1, x2], [y1, y2], color="#1E40AF", lw=1.6)
    ax.add_patch(Circle((64, 30), 2.8, facecolor="#FFFFFF", edgecolor="#1E293B", lw=1.4))

    # Aspiration axiale
    ax.add_patch(Rectangle((81, 25), 11, 10, facecolor="#CBD5E1", edgecolor="#1E293B", lw=2))
    ax.annotate("", xy=(77, 30), xytext=(94, 30),
                arrowprops=dict(arrowstyle="->", lw=2.5, color="#0284C7"))
    ax.text(87, 21.5, "ASPIRATION\nDN 150 (NPSHr 3,8 m)", ha="center", va="top", fontsize=8,
            fontweight="bold", color="#0369A1")

    # Arbre inox 1.4021
    ax.add_patch(Rectangle((16, 27.2), 46, 5.6, facecolor="#94A3B8", edgecolor="#0F172A", lw=1.6))

    # Garniture mécanique GM-PX250-01
    ax.add_patch(Rectangle((43, 24.5), 5.5, 11, facecolor="#FED7AA", edgecolor="#C2410C", lw=1.8))
    ax.text(45.7, 30, "GM", ha="center", va="center", fontsize=8, fontweight="bold", color="#9A3412")

    # Palier / Roulements NU 312 (côté pompe) et 6312 C3 (côté accouplement)
    ax.add_patch(Rectangle((33, 23.5), 6.5, 13, facecolor="#BBF7D0", edgecolor="#15803D", lw=1.8))
    ax.add_patch(Rectangle((20, 23.5), 6.5, 13, facecolor="#BBF7D0", edgecolor="#15803D", lw=1.8))
    # Demi-accouplement
    ax.add_patch(Rectangle((12, 23), 4, 14, facecolor="#475569", edgecolor="#0F172A", lw=1.5))

    # Repères numérotés (callouts)
    callouts = [
        ((74, 40), (76, 46), "1. Corps de pompe (volute GS 400-18)"),
        ((68, 34), (76, 39.5), "2. Roue fermée Ø 340 mm (CuSn10)"),
        ((46, 35.5), (34, 49.5), "4. Garniture mécanique GM-PX250-01 (SiC/C)"),
        ((36, 36.5), (4, 49.5), "5a. Roulement côté pompe NU 312"),
        ((23, 36.5), (4, 43.5), "5b. Roulement accouplement 6312 C3"),
        ((29, 27.5), (4, 14.5), "3. Arbre acier inoxydable 1.4021"),
        ((14, 23), (4, 8.5), "6. Accouplement élastique à entretoise"),
    ]
    for (xy, xytext, label) in callouts:
        ax.annotate(label, xy=xy, xytext=xytext, fontsize=7.8, fontweight="bold", color="#0F172A",
                    bbox=dict(boxstyle="round,pad=0.3", fc="#F8FAFC", ec="#94A3B8", lw=0.8),
                    arrowprops=dict(arrowstyle="->", color="#475569", lw=1.1))

    # Cartouche bas
    ax.text(50, 2, "Débit nominal : 250 m³/h | HMT : 65 m | Vitesse : 1 450 tr/min | Moteur : 55 kW | Document synthétique académique",
            ha="center", fontsize=8, color="#475569",
            bbox=dict(boxstyle="round,pad=0.35", fc="#F1F5F9", ec="#CBD5E1"))
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig01_coupe_pompe.png"), dpi=200)
    plt.close(fig)


def make_fig02_implantation_groupe():
    fig, ax = plt.subplots(figsize=(10, 5.8), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")
    _header(ax, "FIG. 2 — IMPLANTATION SUR CHÂSSIS SKID S-250 (VUE DE DESSUS)",
            "Position des sous-ensembles mécaniques, de l'armoire VF-40 et de l'instrumentation")

    # Châssis S-250
    ax.add_patch(FancyBboxPatch((8, 12), 62, 30, boxstyle="round,pad=0.5",
                                facecolor="#F1F5F9", edgecolor="#334155", lw=2))
    ax.text(10, 39.5, "CHÂSSIS SKID MÉCANO-SOUDÉ S-250 (640 kg total)", fontsize=8.5, fontweight="bold", color="#334155")

    # Pompe
    ax.add_patch(FancyBboxPatch((13, 19), 15, 16, boxstyle="round,pad=0.3",
                                facecolor="#DBEAFE", edgecolor="#1D4ED8", lw=1.8))
    ax.text(20.5, 27, "POMPE\nPX-250-H\n(250 m³/h)", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#1E3A8A")

    # Accouplement
    ax.add_patch(Rectangle((28.5, 24), 7, 6, facecolor="#FED7AA", edgecolor="#C2410C", lw=1.5))
    ax.text(32, 20.5, "Accouplement\n(±0,05 mm)", ha="center", fontsize=7.2, color="#9A3412", fontweight="bold")

    # Arbre & Moteur
    ax.add_patch(FancyBboxPatch((36, 17.5), 25, 19, boxstyle="round,pad=0.3",
                                facecolor="#DCFCE7", edgecolor="#15803D", lw=1.8))
    ax.text(48.5, 27, "MOTEUR ASYNCHRONE\n55 kW — 400 V — 50 Hz\n1 450 tr/min (310 kg)", ha="center", va="center",
            fontsize=8.5, fontweight="bold", color="#14532D")

    # Armoire VF-40
    ax.add_patch(FancyBboxPatch((75, 15), 18, 25, boxstyle="round,pad=0.4",
                                facecolor="#FEF3C7", edgecolor="#B45309", lw=1.8))
    ax.text(84, 27.5, "ARMOIRE\nCOMMANDE\nVF-40\n(Codes E / F)", ha="center", va="center",
            fontsize=8.5, fontweight="bold", color="#78350F")
    ax.annotate("", xy=(61, 27), xytext=(75, 27),
                arrowprops=dict(arrowstyle="<->", lw=1.8, color="#B45309", ls="--"))
    ax.text(68, 29, "Câble 3x35+T", ha="center", fontsize=7.2, color="#78350F")

    # Capteurs (cercles rouges/bleus)
    sensors = [
        (16, 44, "PI / PT-103\n0-16 bar", (18, 35)),
        (25, 44, "FI-102\nDébit", (24, 35)),
        (33, 44, "VT-104\nVibration palier", (32, 30)),
        (48.5, 44, "PT100\nTemp. bobinage", (48.5, 36.5)),
    ]
    for sx, sy, lbl, target in sensors:
        ax.add_patch(Circle((sx, sy), 2.8, facecolor="#FFFFFF", edgecolor="#DC2626", lw=1.6))
        ax.text(sx, sy, lbl.split("\n")[0].split(" ")[0], ha="center", va="center", fontsize=6.5, fontweight="bold", color="#DC2626")
        ax.text(sx, sy + 4.3, lbl, ha="center", va="bottom", fontsize=7.2, color="#0F172A", fontweight="bold")
        ax.plot([sx, target[0]], [sy - 2.8, target[1]], color="#DC2626", lw=1.1, ls=":")

    ax.text(50, 4, "Légende : PI/PT-103 = Pression refoulement | FI-102 = Débitmètre | VT-104 = Capteur vibratoire (<4,5 mm/s) | PT100 = Sonde thermique",
            ha="center", fontsize=7.8, color="#475569", bbox=dict(boxstyle="round,pad=0.35", fc="#F8FAFC", ec="#CBD5E1"))
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig02_implantation_groupe_pompe.png"), dpi=200)
    plt.close(fig)


def make_fig03_schema_unifilaire():
    fig, ax = plt.subplots(figsize=(10, 6.2), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")
    _header(ax, "FIG. 3 — SCHÉMA UNIFILAIRE ARMOIRE DE COMMANDE PX-250-H",
            "Repérage bornier X1, disjoncteur Q1 (125 A), variateur VF-40 (55 kW), voyants et arrêt d'urgence")

    # Bus alimentation 400V
    ax.plot([12, 52], [50, 50], color="#0F172A", lw=2.5)
    ax.text(12, 52, "Réseau 3~ 400 V / 50 Hz (L1, L2, L3 + PE)", fontsize=8.5, fontweight="bold")

    # Descente puissance
    ax.plot([30, 30], [50, 12], color="#0F172A", lw=2.0)
    blocks = [
        (43, "Q1 — Disjoncteur général 125 A\n(Pouvoir coupure 25 kA)", "#FEE2E2", "#B91C1C"),
        (34, "KM1 — Contacteur de ligne 115 A\n(Verrouillé par boucle sécurité)", "#DBEAFE", "#1D4ED8"),
        (24, "VF-40 — Variateur de vitesse 55 kW\n(Codes F01-F08 / Rampes 10 s)", "#FEF3C7", "#B45309"),
    ]
    for y, txt, fc, ec in blocks:
        ax.add_patch(FancyBboxPatch((17, y - 3.2), 26, 6.4, boxstyle="round,pad=0.3",
                                    facecolor=fc, edgecolor=ec, lw=1.6))
        ax.text(30, y, txt, ha="center", va="center", fontsize=7.8, fontweight="bold", color="#0F172A")

    # Bornier X1 et Moteur
    ax.add_patch(Rectangle((24, 15.5), 12, 3, facecolor="#E2E8F0", edgecolor="#334155", lw=1.3))
    ax.text(30, 17, "Bornier X1 (U1/V1/W1)", ha="center", va="center", fontsize=7.2, fontweight="bold")
    ax.add_patch(Circle((30, 9), 4.2, facecolor="#DCFCE7", edgecolor="#15803D", lw=2))
    ax.text(30, 9, "M 3~\n55 kW", ha="center", va="center", fontsize=8, fontweight="bold", color="#14532D")

    # Circuit commande 24V DC à droite
    ax.add_patch(FancyBboxPatch((56, 10), 38, 41, boxstyle="round,pad=0.5",
                                facecolor="#F8FAFC", edgecolor="#475569", lw=1.5, ls="--"))
    ax.text(75, 48.5, "CIRCUIT COMMANDE & SIGNALISATION (24 V DC)", ha="center", fontsize=8.5, fontweight="bold", color="#1E293B")

    # Bornier commande + voyants
    items = [
        (41, "Relais thermique / PT100 (X1:11-12)", "#E2E8F0", "#334155"),
        (34, "Arrêt d'urgence AU (X1:15-16) — Coupure KM1", "#FEE2E2", "#DC2626"),
        (26, "Voyant VERT : Marche pompe (X1:21)", "#DCFCE7", "#16A34A"),
        (19.5, "Voyant ORANGE : Alarme / Surcharge (X1:22)", "#FFEDD5", "#EA580C"),
        (13, "Voyant ROUGE : Défaut arrêt sécurité (X1:23)", "#FEE2E2", "#DC2626"),
    ]
    for y, txt, fc, ec in items:
        ax.add_patch(FancyBboxPatch((59, y - 2.3), 32, 4.6, boxstyle="round,pad=0.2",
                                    facecolor=fc, edgecolor=ec, lw=1.4))
        ax.text(75, y, txt, ha="center", va="center", fontsize=7.6, fontweight="bold", color="#0F172A")

    ax.annotate("", xy=(59, 27), xytext=(43, 24),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#475569"))
    ax.text(51, 27.5, "Bus 24V", fontsize=7, ha="center", color="#475569")

    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig03_schema_unifilaire_armoire_pompe.png"), dpi=200)
    plt.close(fig)


def make_fig04_schema_ti():
    fig, ax = plt.subplots(figsize=(10, 5.8), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")
    _header(ax, "FIG. 4 — SCHÉMA TUYAUTERIE & INSTRUMENTATION (P&ID) LIGNE 3",
            "Boucle d'aspiration, groupe PX-250-H, refoulement, vanne anti-retour et capteurs PT-103 / FI-102 / VT-104")

    # Bac aspiration
    ax.add_patch(Rectangle((6, 16), 14, 22, facecolor="#DBEAFE", edgecolor="#1E3A8A", lw=2))
    ax.text(13, 27, "BAC\nASPIRATION\n(Niveau LSL)", ha="center", va="center", fontsize=8, fontweight="bold", color="#1E3A8A")

    # Ligne horizontale aspiration -> pompe
    ax.plot([20, 44], [24, 24], color="#0284C7", lw=3)
    # Vanne V1
    ax.add_patch(Polygon([[26, 21.5], [26, 26.5], [29, 24]], facecolor="#94A3B8", edgecolor="#0F172A", lw=1.2))
    ax.add_patch(Polygon([[32, 21.5], [32, 26.5], [29, 24]], facecolor="#94A3B8", edgecolor="#0F172A", lw=1.2))
    ax.text(29, 18.5, "V1\n(Isolement)", ha="center", fontsize=7.5, fontweight="bold")
    # Filtre
    ax.add_patch(Rectangle((36, 21), 5, 6, facecolor="#E2E8F0", edgecolor="#334155", lw=1.4))
    ax.text(38.5, 18.5, "Filtre Y", ha="center", fontsize=7.2)

    # Pompe
    ax.add_patch(Circle((49, 24), 5, facecolor="#BFDBFE", edgecolor="#1D4ED8", lw=2))
    ax.text(49, 24, "P-01", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#1E3A8A")

    # Refoulement vertical puis horizontal
    ax.plot([49, 49, 92], [29, 40, 40], color="#0369A1", lw=3)
    # Clapet anti-retour
    ax.add_patch(Rectangle((57, 37.5), 6, 5, facecolor="#FED7AA", edgecolor="#C2410C", lw=1.5))
    ax.text(60, 34, "Clapet AR", ha="center", fontsize=7.5, fontweight="bold")
    # Vanne V2
    ax.add_patch(Polygon([[70, 37.5], [70, 42.5], [73, 40]], facecolor="#94A3B8", edgecolor="#0F172A", lw=1.2))
    ax.add_patch(Polygon([[76, 37.5], [76, 42.5], [73, 40]], facecolor="#94A3B8", edgecolor="#0F172A", lw=1.2))
    ax.text(73, 34, "V2\n(Réglage)", ha="center", fontsize=7.5, fontweight="bold")
    ax.text(88, 43, "Vers réseau\nprocess (6,5 bar)", ha="center", fontsize=8, fontweight="bold", color="#0369A1")

    # Instruments P&ID
    for x, y, tag, desc in [
        (54, 48, "PT-103", "0-16 bar"),
        (82, 48, "FI-102", "250 m³/h"),
        (49, 13, "VT-104", "mm/s RMS"),
    ]:
        ax.add_patch(Circle((x, y), 3.2, facecolor="#FFFFFF", edgecolor="#DC2626", lw=1.6))
        ax.text(x, y, tag, ha="center", va="center", fontsize=6.8, fontweight="bold", color="#DC2626")
        ax.text(x, y - 4.8 if y < 20 else y + 4.2, desc, ha="center", fontsize=7, fontweight="bold")
        if y > 40:
            ax.plot([x, x], [40, y - 3.2], color="#DC2626", lw=1.2, ls="--")
        else:
            ax.plot([x, x], [19, y + 3.2], color="#DC2626", lw=1.2, ls="--")

    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig04_schema_ti_ligne_pompage.png"), dpi=200)
    plt.close(fig)


def make_fig05_plan_maintenance():
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    tasks = [
        ("Contrôle visuel, fuite garniture, bruit", [250, 500, 1000, 2000, 4000, 8000], "#3B82F6"),
        ("Graissage roulements 6312 / NU 312 (25 g NLGI 2)", [1000, 2000, 4000, 8000], "#10B981"),
        ("Contrôle alignement laser (tol. 0,05 mm)", [1000, 2000, 4000, 8000], "#06B6D4"),
        ("Analyse vibratoire FFT & thermographie IR", [2000, 4000, 8000], "#F59E0B"),
        ("Inspection garniture mécanique GM-PX250-01", [4000, 8000], "#EF4444"),
        ("Révision partielle & remplacement roulements", [8000], "#7C3AED"),
    ]
    intervals = ["250 h", "500 h", "1 000 h", "2 000 h", "4 000 h", "8 000 h"]
    x_map = {250: 0, 500: 1, 1000: 2, 2000: 3, 4000: 4, 8000: 5}
    y_pos = np.arange(len(tasks))[::-1]
    for idx, (label, hrs, col) in enumerate(tasks):
        y = y_pos[idx]
        for h in hrs:
            ax.scatter(x_map[h], y, s=260, color=col, edgecolors="#0F172A", lw=1.2, zorder=3)
            ax.text(x_map[h], y, "✓", ha="center", va="center", color="white", fontsize=9, fontweight="bold", zorder=4)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([t[0] for t in tasks], fontsize=8.5, fontweight="bold")
    ax.set_xticks(range(len(intervals)))
    ax.set_xticklabels(intervals, fontsize=9, fontweight="bold")
    ax.set_xlim(-0.5, 5.5)
    ax.set_ylim(-0.7, len(tasks) - 0.3)
    ax.grid(axis="both", linestyle="--", alpha=0.45)
    ax.set_title("FIG. 5 — PLAN DE MAINTENANCE PRÉVENTIVE CONSOLIDÉ PX-250-H (250 h à 8 000 h)",
                 fontsize=10.5, fontweight="bold", pad=12, color="#0F172A")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig05_plan_maintenance_preventive.png"), dpi=200)
    plt.close(fig)


def make_fig06_vue_eclatee():
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")
    _header(ax, "FIG. 6 — VUE ÉCLATÉE ENSEMBLE ARBRE, ROULEMENTS ET GARNITURE MÉCANIQUE",
            "Ordre de montage axial PX-250-H — Garniture GM-PX250-01 (pression différentielle max 10 bar)")

    # Axe central
    ax.plot([6, 94], [25, 25], color="#94A3B8", lw=1.2, ls="-.")
    parts = [
        (10, 14, 16, "#94A3B8", "1. Arbre\n1.4021"),
        (26, 7, 18, "#BBF7D0", "2. Rlt\n6312 C3"),
        (36, 7, 18, "#BBF7D0", "3. Rlt\nNU 312"),
        (46, 5, 16, "#E2E8F0", "4. Bague\nbutée"),
        (54, 10, 19, "#FED7AA", "5. Garniture\nGM-PX250-01"),
        (67, 7, 15, "#DBEAFE", "6. Chemise\narbre"),
        (77, 10, 22, "#BFDBFE", "7. Roue\nCuSn10"),
        (89, 4, 12, "#CBD5E1", "8. Écrou\nserrage"),
    ]
    for x, w, h, fc, lbl in parts:
        ax.add_patch(FancyBboxPatch((x, 25 - h / 2), w, h, boxstyle="round,pad=0.25",
                                    facecolor=fc, edgecolor="#1E293B", lw=1.6))
        ax.text(x + w / 2, 25, lbl, ha="center", va="center", fontsize=7.3, fontweight="bold", color="#0F172A")

    ax.annotate("", xy=(92, 9), xytext=(12, 9),
                arrowprops=dict(arrowstyle="->", lw=2, color="#1D4ED8"))
    ax.text(52, 5.5, "Sens de montage axial depuis le palier accouplement vers la volute (Couple écrou de roue : 110 N·m)",
            ha="center", fontsize=8, fontweight="bold", color="#1E3A8A")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig06_vue_eclatee_arbre_etancheite.png"), dpi=200)
    plt.close(fig)


def make_fig07_spectre_vibratoire():
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    freq = np.linspace(5, 350, 1400)
    baseline = 0.25 + 0.08 * np.sin(freq / 7) ** 2
    # 1X = 24.2 Hz (1450 rpm), 2X = 48.4 Hz, BPFO = 118 Hz + sidebands
    sig_fault = (baseline
                 + 1.8 * np.exp(-((freq - 24.2) / 1.8) ** 2)
                 + 0.9 * np.exp(-((freq - 48.4) / 2.0) ** 2)
                 + 6.4 * np.exp(-((freq - 118.0) / 2.2) ** 2)
                 + 2.5 * np.exp(-((freq - 93.8) / 1.8) ** 2)
                 + 2.4 * np.exp(-((freq - 142.2) / 1.8) ** 2))
    sig_ok = (baseline
              + 1.4 * np.exp(-((freq - 24.2) / 1.8) ** 2)
              + 0.5 * np.exp(-((freq - 48.4) / 2.0) ** 2))

    ax.plot(freq, sig_fault, color="#DC2626", lw=1.6, label="Relevé défaut palier accouplement (8,4 mm/s RMS — code E05)")
    ax.plot(freq, sig_ok, color="#16A34A", lw=1.4, ls="--", label="État sain après remplacement 6312 C3 (2,9 mm/s RMS)")
    ax.axhline(4.5, color="#F59E0B", ls=":", lw=1.5, label="Seuil alarme ISO 10816 (4,5 mm/s)")
    ax.axhline(7.1, color="#991B1B", ls="-.", lw=1.5, label="Seuil arrêt sécurité (7,1 mm/s)")

    ax.annotate("Pic BPFO = 118 Hz\n(Défaut bague externe 6312)\n+ bandes latérales ±24,2 Hz",
                xy=(118, 6.7), xytext=(140, 4.9), fontsize=8.0, fontweight="bold", color="#991B1B",
                bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec="#DC2626"),
                arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.4))
    ax.set_ylim(0, 8.2)
    ax.annotate("1X = 24,2 Hz\n(1 450 tr/min)", xy=(24.2, 2.1), xytext=(32, 3.2),
                fontsize=7.8, fontweight="bold", arrowprops=dict(arrowstyle="->", color="#334155"))

    ax.set_xlabel("Fréquence (Hz)", fontsize=9, fontweight="bold")
    ax.set_ylabel("Vitesse vibratoire (mm/s)", fontsize=9, fontweight="bold")
    ax.set_title("FIG. 7 — SPECTRE VIBRATOIRE FFT PALIER ACCOUPLEMENT (PX-250-H — VIB-031)",
                 fontsize=10.5, fontweight="bold")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(alpha=0.35)
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig07_spectre_vibratoire.png"), dpi=200)
    plt.close(fig)


def make_fig08_thermographie_groupe():
    fig, ax = plt.subplots(figsize=(9.5, 5.5), dpi=200)
    y, x = np.mgrid[0:200, 0:320]
    temp = 26 + 10 * (x / 320.0)
    # 3 points chauds : Sp1 palier accouplement (78°C), Sp2 corps pompe (61°C), Sp3 garniture (49°C)
    temp += 50 * np.exp(-((x - 95) ** 2 + (y - 95) ** 2) / (2 * 26 ** 2))
    temp += 30 * np.exp(-((x - 200) ** 2 + (y - 115) ** 2) / (2 * 32 ** 2))
    temp += 18 * np.exp(-((x - 148) ** 2 + (y - 80) ** 2) / (2 * 18 ** 2))
    im = ax.imshow(temp, cmap="inferno", vmin=23, vmax=95, origin="lower", aspect="auto")
    cbar = fig.colorbar(im, ax=ax, pad=0.02)
    cbar.set_label("Température de surface (°C) — émissivité ε = 0,92", fontsize=8.5, fontweight="bold")

    spots = [
        (95, 95, "Sp1 : Palier accouplement\n78 °C (Alarme > 75 °C)", (30, 155)),
        (200, 115, "Sp2 : Corps de pompe\n61 °C (Normal)", (215, 165)),
        (148, 80, "Sp3 : Presse-étoupe\n49 °C (Normal)", (130, 25)),
    ]
    for sx, sy, lbl, txtpos in spots:
        ax.plot(sx, sy, "o", ms=8, mfc="none", mec="#FFFFFF", mew=2)
        ax.annotate(lbl, xy=(sx, sy), xytext=txtpos, fontsize=8, fontweight="bold", color="#FFFFFF",
                    bbox=dict(boxstyle="round,pad=0.3", fc="#0F172A", ec="#F59E0B", alpha=0.88),
                    arrowprops=dict(arrowstyle="->", color="#FFFFFF", lw=1.3))
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("FIG. 8 — THERMOGRAPHIE INFRAROUGE GROUPE PX-250-H (CHARGE 80 %)",
                 fontsize=10.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig08_thermographie_groupe.png"), dpi=200)
    plt.close(fig)


def make_fig09_circuit_air_huile():
    fig, ax = plt.subplots(figsize=(10, 5.8), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")
    _header(ax, "FIG. 9 — CIRCUIT AIR ET HUILE COMPRESSEUR À VIS AC-90 (COMP-B-02)",
            "AIRVOL Compressors — Débit 15,5 m³/min, 7,5 bar, huile ISO VG 46, alarme refoulement 100 °C")

    boxes = [
        (5, 30, 13, 14, "#E2E8F0", "#334155", "1. Filtre air\n(ΔP < 0,08 bar)\nCode A03"),
        (22, 30, 13, 14, "#DBEAFE", "#1D4ED8", "2. Vanne\nadmission\n(Mise à vide)"),
        (39, 30, 15, 14, "#BFDBFE", "#1E3A8A", "3. Bloc vis\n90 kW\n(Paliers vis)"),
        (58, 30, 15, 14, "#FEF3C7", "#B45309", "4. Réservoir\nséparateur\nhuile/air"),
        (78, 30, 16, 14, "#DCFCE7", "#15803D", "5. Sécheur\nDR-120\n(Rosée +3 °C)"),
        (58, 9, 15, 13, "#FFEDD5", "#C2410C", "6. Refroidisseur\nhuile + vanne\nthermostatique"),
        (37, 9, 15, 13, "#FEE2E2", "#B91C1C", "7. Filtre à huile\nISO VG 46\nCode A02"),
    ]
    for x, y, w, h, fc, ec, txt in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35", facecolor=fc, edgecolor=ec, lw=1.7))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=7.6, fontweight="bold", color="#0F172A")

    # Flèches air + huile
    arrows = [
        ((18, 37), (22, 37), "#0284C7", "Air"),
        ((35, 37), (39, 37), "#0284C7", ""),
        ((54, 37), (58, 37), "#D97706", "Air+Huile\n85-100 °C"),
        ((73, 37), (78, 37), "#0284C7", "Air 7,5 bar"),
        ((65.5, 30), (65.5, 22), "#C2410C", "Huile chaude"),
        ((58, 15.5), (52, 15.5), "#C2410C", ""),
        ((44.5, 22), (44.5, 30), "#C2410C", "Injection refroidie"),
    ]
    for p1, p2, col, lbl in arrows:
        ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle="->", lw=2.0, color=col))
        if lbl:
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
            ax.text(mx, my + 2.5, lbl, ha="center", fontsize=6.8, fontweight="bold", color=col)

    ax.text(50, 2.5, "Points de mesure : TT-201 (Sortie bloc vis, alarme 100 °C / arrêt 105 °C) | PT-202 (Pression huile) | ΔP séparateur < 1,0 bar (A04)",
            ha="center", fontsize=7.6, color="#475569", bbox=dict(boxstyle="round,pad=0.3", fc="#F8FAFC", ec="#CBD5E1"))
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig09_circuit_air_huile_compresseur.png"), dpi=200)
    plt.close(fig)


def make_fig10_controleur_compresseur():
    fig, ax = plt.subplots(figsize=(9.5, 5.5), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")
    _header(ax, "FIG. 10 — FAÇADE DU CONTRÔLEUR ÉLECTRONIQUE AC-90 (COMP-B-02)",
            "Afficheur LCD 5 lignes, touches de navigation et voyants d'état (Vert Marche / Orange Alarme / Rouge Défaut)")

    ax.add_patch(FancyBboxPatch((10, 8), 80, 40, boxstyle="round,pad=0.8",
                                facecolor="#334155", edgecolor="#0F172A", lw=2.5))
    # Écran LCD
    ax.add_patch(Rectangle((15, 24), 45, 19, facecolor="#0F172A", edgecolor="#64748B", lw=1.8))
    lcd_text = ("COMPRESSEUR  COMP-B-02\n"
                "ETAT : MARCHE EN CHARGE\n"
                "TEMP REF : 87 °C  (Alarme 100 °C)\n"
                "PRESSION : 7,4 bar\n"
                "HEURES   : 4 218 h  | ALARME : --")
    ax.text(17.5, 39.5, lcd_text, family="monospace", fontsize=8.5, color="#4ADE80", va="top", fontweight="bold")

    # Touches
    keys = ["F1", "F2", "F3", "ESC", "ENT", "RESET"]
    for i, k in enumerate(keys):
        kx = 15 + i * 7.6
        fc = "#DC2626" if k == "RESET" else "#94A3B8"
        tc = "#FFFFFF" if k == "RESET" else "#0F172A"
        ax.add_patch(FancyBboxPatch((kx, 13), 6.2, 5.5, boxstyle="round,pad=0.2", facecolor=fc, edgecolor="#1E293B", lw=1.2))
        ax.text(kx + 3.1, 15.75, k, ha="center", va="center", fontsize=7.5, fontweight="bold", color=tc)

    # 3 Voyants à droite
    leds = [
        (39, "#7F1D1D", "#EF4444", "DÉFAUT (Arrêt sécurité A02, A05-A08)"),
        (30, "#F59E0B", "#FBBF24", "ALARME (Seuil pré-arrêt A01, A03, A04)"),
        (21, "#22C55E", "#4ADE80", "MARCHE (Sous tension / En charge)"),
    ]
    for ly, fc, ec, desc in leds:
        ax.add_patch(Circle((68, ly), 2.8, facecolor=fc, edgecolor=ec, lw=2))
        ax.text(72.5, ly, desc.split(" (")[0], va="center", fontsize=8.5, fontweight="bold", color="#FFFFFF")
        ax.text(72.5, ly - 2.6, "(" + desc.split(" (")[1], va="center", fontsize=6.5, color="#CBD5E1")

    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig10_controleur_compresseur.png"), dpi=200)
    plt.close(fig)


def make_fig11_courbe_pompe():
    fig, ax1 = plt.subplots(figsize=(9.5, 5.2), dpi=200)
    q = np.linspace(0, 340, 200)
    hmt = 82 - 0.000272 * (q ** 2)
    eff = 82 * np.exp(-((q - 245) / 135) ** 2)
    npsh = 1.6 + 0.0000352 * (q ** 2)

    l1 = ax1.plot(q, hmt, color="#1D4ED8", lw=2.4, label="HMT (m)")
    ax1.plot(q, eff, color="#16A34A", lw=2.0, ls="--", label="Rendement η (%)")
    ax1.scatter([250], [65], color="#DC2626", s=80, zorder=5)
    ax1.annotate("Point nominal (BEP)\n250 m³/h @ 65 m (η = 82 %)", xy=(250, 65), xytext=(155, 73),
                 fontsize=8.2, fontweight="bold", color="#991B1B",
                 bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec="#DC2626"),
                 arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.4))
    ax1.axvspan(140, 280, color="#DBEAFE", alpha=0.35, label="Plage admissible (140-280 m³/h)")
    ax1.set_xlabel("Débit Q (m³/h)", fontsize=9, fontweight="bold")
    ax1.set_ylabel("HMT (m) / Rendement (%)", fontsize=9, fontweight="bold", color="#1E3A8A")
    ax1.set_ylim(0, 95)
    ax1.grid(alpha=0.35)

    ax2 = ax1.twinx()
    l2 = ax2.plot(q, npsh, color="#EA580C", lw=2.0, ls="-.", label="NPSH requis (m)")
    ax2.scatter([250], [3.8], color="#EA580C", s=60, zorder=5)
    ax2.annotate("NPSHr = 3,8 m", xy=(250, 3.8), xytext=(270, 5.2), fontsize=8, fontweight="bold", color="#9A3412")
    ax2.set_ylabel("NPSH requis (m)", fontsize=9, fontweight="bold", color="#C2410C")
    ax2.set_ylim(0, 10)

    lines = l1 + ax1.get_lines()[1:2] + l2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc="lower left", fontsize=8)
    ax1.set_title("FIG. 11 — COURBES CARACTÉRISTIQUES H(Q), RENDEMENT ET NPSH — PX-250-H",
                  fontsize=10.2, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig11_courbe_pompe_hmt_npsh.png"), dpi=200)
    plt.close(fig)


def make_fig12_demarreur_etoile_triangle():
    fig, ax = plt.subplots(figsize=(9.5, 5.4), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 54)
    ax.axis("off")
    _header(ax, "FIG. 12 — DÉMARRAGE ÉTOILE-TRIANGLE (Y-Δ) COMPRESSEUR AC-90 (90 kW)",
            "Verrouillage mécanique & électrique KM2/KM3, relais de phases RM1, temporisation T1 = 8 s")

    # Contacteurs
    for x, y, w, h, fc, ec, txt in [
        (12, 34, 20, 9, "#DBEAFE", "#1D4ED8", "Q1 Disjoncteur 200 A\n+ Relais phases RM1 (A07)"),
        (12, 20, 20, 9, "#DCFCE7", "#15803D", "KM1 Contacteur ligne\n(Alim. U1-V1-W1)"),
        (42, 20, 20, 9, "#FEF3C7", "#B45309", "KM3 Couplage Étoile (Y)\n(Fermé 0 à 8 s)"),
        (70, 20, 20, 9, "#FFEDD5", "#C2410C", "KM2 Couplage Triangle (Δ)\n(Marche permanente)"),
        (42, 5, 48, 9, "#E2E8F0", "#334155", "Moteur AC-90 (90 kW — 400 V — 162 A nom.)\nSonde PTC bobinage + Relais thermique F1"),
    ]:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3", facecolor=fc, edgecolor=ec, lw=1.6))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=7.6, fontweight="bold")

    ax.annotate("", xy=(22, 29), xytext=(22, 34), arrowprops=dict(arrowstyle="->", lw=2))
    ax.annotate("", xy=(52, 14), xytext=(52, 20), arrowprops=dict(arrowstyle="->", lw=2))
    ax.annotate("", xy=(80, 14), xytext=(80, 20), arrowprops=dict(arrowstyle="->", lw=2))
    ax.annotate("", xy=(70, 24.5), xytext=(62, 24.5),
                arrowprops=dict(arrowstyle="<->", lw=1.8, color="#DC2626"))
    ax.text(66, 27, "Verrouillage\nméc. + élec.", ha="center", fontsize=7, fontweight="bold", color="#DC2626")

    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig12_schema_demarreur_etoile_triangle.png"), dpi=200)
    plt.close(fig)


def make_fig13_cycle_secheur():
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")
    _header(ax, "FIG. 13 — CYCLE FRIGORIFIQUE ET ÉCHANGEUR SÉCHEUR DR-120 (AVAL AC-90)",
            "Point de rosée sous pression +3 °C (codes S01-S05 distincts des codes A01-A10 du compresseur)")

    steps = [
        (6, 22, 18, 14, "#FEE2E2", "#DC2626", "Entrée Air Humide\n35-45 °C / 7,5 bar"),
        (30, 22, 20, 14, "#DBEAFE", "#1D4ED8", "Échangeur Air/Air\n& Évaporateur R410A\n(Refroidissement +3 °C)"),
        (56, 22, 18, 14, "#DCFCE7", "#15803D", "Séparateur\n& Purgeur auto\n(Condensats)"),
        (79, 22, 16, 14, "#E0F2FE", "#0369A1", "Sortie Air Sec\nRosée +3 °C\n(Vers réseau)"),
    ]
    for x, y, w, h, fc, ec, txt in steps:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35", facecolor=fc, edgecolor=ec, lw=1.6))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=7.6, fontweight="bold")
    for x1, x2 in [(24, 30), (50, 56), (74, 79)]:
        ax.annotate("", xy=(x2, 29), xytext=(x1, 29), arrowprops=dict(arrowstyle="->", lw=2, color="#0284C7"))
    ax.text(50, 7, "Seuils DR-120 : S01 = Point de rosée haut (> +10 °C) | S03 = Défaut purgeur condensats | S04 = Haute pression fluide frigo",
            ha="center", fontsize=7.6, color="#475569", bbox=dict(boxstyle="round,pad=0.3", fc="#F8FAFC", ec="#CBD5E1"))
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig13_cycle_secheur_dr120.png"), dpi=200)
    plt.close(fig)


def make_fig14_coffret_local_pompe():
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")
    _header(ax, "FIG. 14 — FAÇADE COFFRET DE COMMANDE LOCAL PX-250-H (POMPE-A-01)",
            "Disposition des voyants (similaire au contrôleur AC-90 — vérifier la plaque signalétique)")

    ax.add_patch(FancyBboxPatch((15, 8), 70, 36, boxstyle="round,pad=0.6",
                                facecolor="#475569", edgecolor="#0F172A", lw=2.2))
    ax.add_patch(Rectangle((20, 22), 34, 16, facecolor="#0F172A", edgecolor="#94A3B8", lw=1.5))
    ax.text(22, 35, "HYDROTEC  PX-250-H\nVARIATEUR VF-40 : MARCHE\nDEBIT : 248 m3/h | 6,5 bar\nALARME : --",
            family="monospace", fontsize=8.2, color="#38BDF8", va="top", fontweight="bold")
    for ly, fc, lbl in [(35, "#EF4444", "DEFAUT (Arrêt)"), (27, "#F59E0B", "ALARME (Voyant orange)"), (19, "#22C55E", "MARCHE")]:
        ax.add_patch(Circle((62, ly), 2.5, facecolor=fc, edgecolor="#FFFFFF", lw=1.5))
        ax.text(66, ly, lbl, va="center", fontsize=8, fontweight="bold", color="#FFFFFF")
    ax.add_patch(FancyBboxPatch((20, 11), 24, 6, boxstyle="round,pad=0.2", facecolor="#E2E8F0", edgecolor="#0F172A"))
    ax.text(32, 14, "PLAQUE : POMPE-A-01\n55 kW | 250 m³/h | 65 m", ha="center", va="center", fontsize=7.2, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig14_coffret_local_pompe.png"), dpi=200)
    plt.close(fig)


def make_fig15_thermographie_compresseur():
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=200)
    y, x = np.mgrid[0:180, 0:300]
    temp = 32 + 12 * (x / 300.0)
    temp += 57 * np.exp(-((x - 110) ** 2 + (y - 95) ** 2) / (2 * 24 ** 2))  # Bloc vis 101°C
    temp += 34 * np.exp(-((x - 215) ** 2 + (y - 90) ** 2) / (2 * 28 ** 2))  # Séparateur 78°C
    im = ax.imshow(temp, cmap="inferno", vmin=28, vmax=108, origin="lower", aspect="auto")
    cbar = fig.colorbar(im, ax=ax, pad=0.02)
    cbar.set_label("Température (°C)", fontsize=8.5, fontweight="bold")
    ax.annotate("Sp1 : Sortie bloc vis\n101 °C (Alarme A01 > 100 °C)", xy=(110, 95), xytext=(22, 142),
                fontsize=8, fontweight="bold", color="#FFFFFF",
                bbox=dict(boxstyle="round,pad=0.3", fc="#0F172A", ec="#EF4444"),
                arrowprops=dict(arrowstyle="->", color="#FFFFFF", lw=1.4))
    ax.annotate("Sp2 : Réservoir huile\n78 °C (Normal < 95 °C)", xy=(215, 90), xytext=(175, 142),
                fontsize=8, fontweight="bold", color="#FFFFFF",
                bbox=dict(boxstyle="round,pad=0.3", fc="#0F172A", ec="#F59E0B"),
                arrowprops=dict(arrowstyle="->", color="#FFFFFF", lw=1.4))
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("FIG. 15 — THERMOGRAPHIE BLOC VIS AC-90 LORS D'UNE ALARME A01 (101 °C)",
                 fontsize=10.2, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "fig15_thermographie_compresseur.png"), dpi=200)
    plt.close(fig)


def make_architecture_diagrams():
    """Régénère architecture_cible.png et parcours_requete.png sans aucune troncature."""
    # 1. Architecture cible
    fig, ax = plt.subplots(figsize=(12, 7.6), dpi=200)
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 76)
    ax.axis("off")
    ax.text(1, 74, "A. ARCHITECTURE EN LIGNE — TRAITEMENT D'UNE REQUÊTE & POINTS DE CONTRÔLE (CP1-CP5)",
            fontsize=10.5, fontweight="bold", color="#0F172A")

    def box(x, y, w, h, title, sub, fc="#EFF6FF", ec="#1D4ED8"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", facecolor=fc, edgecolor=ec, lw=1.6))
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center", fontsize=8.2, fontweight="bold", color="#0F172A")
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=7.0, color="#334155")

    def cp(x, y, tag):
        ax.add_patch(Circle((x, y), 1.9, facecolor="#DC2626", edgecolor="#FFFFFF", lw=1.2, zorder=5))
        ax.text(x, y, tag, ha="center", va="center", fontsize=6.5, fontweight="bold", color="#FFFFFF", zorder=6)

    box(3, 62, 24, 8, "Utilisateurs", "Technicien (N1/Senior)\nResponsable maintenance", "#F1F5F9", "#475569")
    box(35, 62, 34, 8, "Interface Web (Streamlit)", "Question FR, photo, citations,\nécran d'approbation ticket", "#EFF6FF", "#2563EB")
    box(77, 62, 38, 8, "API & Contrôle d'accès (FastAPI)", "Authentification, groupes,\nquotas et journalisation", "#EFF6FF", "#2563EB")

    box(25, 48, 70, 8, "Orchestrateur Agentique (LangGraph / LangChain)",
        "Analyse demande & image, limites (<=3 MCP, <=6 LLM, <=60s), interruption humaine", "#FEF3C7", "#D97706")

    box(3, 33, 32, 9.5, "RAG Multimodal", "Qdrant (texte + CLIP) +\nFusion RRF + Reranking", "#ECFDF5", "#059669")
    box(39, 33, 30, 9.5, "Modèle Vision-Langage", "Qwen2.5-VL-7B-Instruct\n(Lecture photo + rédaction)", "#ECFDF5", "#059669")
    box(73, 33, 24, 9.5, "Client & Serveur MCP", "get_equipment_history\nget_open_tickets / create_ticket", "#ECFDF5", "#059669")
    box(101, 33, 16, 9.5, "Stockage", "Qdrant + MinIO\n+ PostgreSQL", "#F1F5F9", "#475569")

    box(15, 20, 72, 7.5, "Vérification des références & sorties structurées (Pydantic)",
        "Contrôle programmatique : existence document/page, soutien de l'affirmation, gestion d'incertitude", "#FEF2F2", "#DC2626")

    box(3, 8, 34, 7.5, "Réponse sourcée / Clarification", "Citations vérifiées ou abstention", "#EFF6FF", "#2563EB")
    box(43, 8, 34, 7.5, "Validation humaine", "Relecture contenu exact & jeton", "#FEF3C7", "#D97706")
    box(83, 8, 34, 7.5, "Création ticket via MCP", "Vérif. droits + clé idempotence", "#ECFDF5", "#059669")

    # Arrows
    ax.annotate("", xy=(35, 66), xytext=(27, 66), arrowprops=dict(arrowstyle="->", lw=1.6))
    ax.annotate("", xy=(77, 66), xytext=(69, 66), arrowprops=dict(arrowstyle="->", lw=1.6))
    cp(73, 66, "CP1")
    ax.annotate("", xy=(60, 56), xytext=(95, 62), arrowprops=dict(arrowstyle="->", lw=1.6))
    for tx in [19, 54, 85]:
        ax.annotate("", xy=(tx, 42.5), xytext=(60, 48), arrowprops=dict(arrowstyle="->", lw=1.4))
    cp(39, 45.2, "CP2")
    cp(74, 45.2, "CP3")
    ax.plot([35, 39], [37.5, 37.5], color="#475569", lw=1.1, ls=":")
    ax.plot([97, 101], [37.5, 37.5], color="#475569", lw=1.1, ls=":")
    for sx in [19, 54, 85]:
        ax.annotate("", xy=(51, 27.5), xytext=(sx, 33), arrowprops=dict(arrowstyle="->", lw=1.3))
    ax.annotate("", xy=(20, 15.5), xytext=(40, 20), arrowprops=dict(arrowstyle="->", lw=1.5))
    cp(30, 17.8, "CP4")
    ax.annotate("", xy=(43, 11.7), xytext=(37, 11.7), arrowprops=dict(arrowstyle="->", lw=1.5))
    cp(40, 11.7, "CP5")
    ax.annotate("", xy=(83, 11.7), xytext=(77, 11.7), arrowprops=dict(arrowstyle="->", lw=1.5))

    # Bandeau B Ingestion
    ax.plot([1, 119], [5.8, 5.8], color="#94A3B8", lw=1, ls="--")
    ax.text(1, 3.8, "B. INGESTION HORS LIGNE :  Corpus (50 docs)  →  PyMuPDF + OCR local  →  Découpage (passages, tableaux, figures)  →  Embeddings + CLIP  →  Qdrant + MinIO + PostgreSQL",
            fontsize=7.6, fontweight="bold", color="#334155",
            bbox=dict(boxstyle="round,pad=0.35", fc="#F8FAFC", ec="#CBD5E1"))

    fig.tight_layout()
    fig.savefig(os.path.join(DIAG_DIR, "architecture_cible.png"), dpi=200)
    plt.close(fig)

    # 2. Parcours requête
    fig, ax = plt.subplots(figsize=(12, 3.0), dpi=200)
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 30)
    ax.axis("off")
    steps = [
        ("1. Droits (CP1)", "Identité et groupes\nvérifiés en entrée", "#EFF6FF", "#2563EB"),
        ("2. Image", "Le VLM décrit la\nphoto & plaque", "#EFF6FF", "#2563EB"),
        ("3. Recherche (CP2)", "Passages & figures\nautorisés seulement", "#ECFDF5", "#059669"),
        ("4. Historique (CP3)", "Appel MCP si\nnécessaire (<=3)", "#ECFDF5", "#059669"),
        ("5. Rédaction", "Réponse structurée\nou clarification", "#FEF3C7", "#D97706"),
        ("6. Contrôle (CP4)", "Citations vérifiées\npuis restitution", "#FEF2F2", "#DC2626"),
    ]
    for i, (t, s, fc, ec) in enumerate(steps):
        x = 2 + i * 19.6
        ax.add_patch(FancyBboxPatch((x, 5), 17.2, 18, boxstyle="round,pad=0.4", facecolor=fc, edgecolor=ec, lw=1.6))
        ax.text(x + 8.6, 17.5, t, ha="center", va="center", fontsize=8.0, fontweight="bold", color="#0F172A")
        ax.text(x + 8.6, 10.5, s, ha="center", va="center", fontsize=7.2, color="#334155")
        if i < 5:
            ax.annotate("", xy=(x + 19.6, 14), xytext=(x + 17.4, 14),
                        arrowprops=dict(arrowstyle="->", lw=1.6, color="#334155"))
    fig.tight_layout()
    fig.savefig(os.path.join(DIAG_DIR, "parcours_requete.png"), dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    make_fig01_coupe_pompe()
    make_fig02_implantation_groupe()
    make_fig03_schema_unifilaire()
    make_fig04_schema_ti()
    make_fig05_plan_maintenance()
    make_fig06_vue_eclatee()
    make_fig07_spectre_vibratoire()
    make_fig08_thermographie_groupe()
    make_fig09_circuit_air_huile()
    make_fig10_controleur_compresseur()
    make_fig11_courbe_pompe()
    make_fig12_demarreur_etoile_triangle()
    make_fig13_cycle_secheur()
    make_fig14_coffret_local_pompe()
    make_fig15_thermographie_compresseur()
    make_architecture_diagrams()
    print("Generated all 15 corpus figures + 2 architecture diagrams!")
