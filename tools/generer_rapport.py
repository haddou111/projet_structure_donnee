#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère le rapport de projet au format DOCX puis PDF.

Usage : python tools/generer_rapport.py
Prérequis : python-docx, matplotlib (figures déjà générées) et Microsoft Word
(pour la conversion DOCX -> PDF via COM).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_RAPPORT = RACINE / "rapport"
DOSSIER_IMAGES = DOSSIER_RAPPORT / "images"
FICHIER_STATS = RACINE / "resultats" / "statistiques.json"
FICHIER_SOURCE = RACINE / "huffman.py"
NOM_BASE = "RAPPORT_Huffman_HADDOU_MALLAL"
CHEMIN_DOCX = DOSSIER_RAPPORT / (NOM_BASE + ".docx")
CHEMIN_PDF = DOSSIER_RAPPORT / (NOM_BASE + ".pdf")

BLEU_FONCE = RGBColor(0x1F, 0x38, 0x64)
BLEU = RGBColor(0x2E, 0x5C, 0x9A)
GRIS = RGBColor(0x55, 0x5F, 0x6D)
VERT = RGBColor(0x1B, 0x5E, 0x20)
NOIR = RGBColor(0x22, 0x22, 0x22)

NOM_ETUDIANTS = "HADDOU Outalha & MALLAL Yassine"
TITRE_COURT = "Structures de Données — Codage de Huffman"


# ---------------------------------------------------------------------------
# Utilitaires de mise en forme python-docx
# ---------------------------------------------------------------------------

def mettre_a_jour_champs_ruban(element) -> None:
    """Force Word à recalculer les champs (PAGE, NUMPAGES, TOC) à l'ouverture."""
    settings = element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)


def ombrer_cellule(cellule, couleur_hex: str) -> None:
    """Applique une couleur de fond à une cellule de tableau."""
    tnc = OxmlElement("w:shd")
    tnc.set(qn("w:val"), "clear")
    tnc.set(qn("w:color"), "auto")
    tnc.set(qn("w:fill"), couleur_hex)
    cellule._tc.get_or_add_tcPr().append(tnc)


def marges_cellule(cellule, haut=70, bas=70, gauche=110, droite=110) -> None:
    """Définit les marges internes d'une cellule (en twips)."""
    tcPr = cellule._tc.get_or_add_tcPr()
    marques = OxmlElement("w:tcMar")
    for cote, valeur in (("top", haut), ("bottom", bas), ("start", gauche), ("end", droite)):
        noeud = OxmlElement(f"w:{cote}")
        noeud.set(qn("w:w"), str(valeur))
        noeud.set(qn("w:type"), "dxa")
        marques.append(noeud)
    tcPr.append(marques)


def bordures_paragraphe(paragraphe, couleur="1F3864", taille=6, cote="bottom") -> None:
    """Ajoute une bordure sous un paragraphe (utilisé pour les titres)."""
    pPr = paragraphe._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bordure = OxmlElement(f"w:{cote}")
    bordure.set(qn("w:val"), "single")
    bordure.set(qn("w:sz"), str(taille))
    bordure.set(qn("w:space"), "4")
    bordure.set(qn("w:color"), couleur)
    pBdr.append(bordure)
    pPr.append(pBdr)


def ajouter_champ(paragraphe, instruction: str) -> None:
    """Insère un champ Word simple (PAGE, NUMPAGES, etc.) dans un paragraphe."""
    run = paragraphe.add_run()
    debut = OxmlElement("w:fldChar")
    debut.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    fin = OxmlElement("w:fldChar")
    fin.set(qn("w:fldCharType"), "end")
    run._r.append(debut)
    run._r.append(instr)
    run._r.append(fin)


def ajouter_table_des_matieres(doc: Document) -> None:
    """Insère un champ TOC (table des matières automatique) dans le document."""
    paragraphe = doc.add_paragraph()
    run = paragraphe.add_run()
    debut = OxmlElement("w:fldChar")
    debut.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    separateur = OxmlElement("w:fldChar")
    separateur.set(qn("w:fldCharType"), "separate")
    texte = OxmlElement("w:t")
    texte.text = "Table des matières (mettre à jour le champ dans Word si nécessaire)."
    fin = OxmlElement("w:fldChar")
    fin.set(qn("w:fldCharType"), "end")
    run._r.append(debut)
    run._r.append(instr)
    run._r.append(separateur)
    run._r.append(texte)
    run._r.append(fin)


# ---------------------------------------------------------------------------
# Styles et briques de contenu
# ---------------------------------------------------------------------------

def configurer_styles(doc: Document) -> None:
    """Configure les styles de base du rapport."""
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = NOIR
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.12
    rPr = normal.element.get_or_add_rPr()
    rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

    for nom, taille, couleur, avant, apres in (
        ("Heading 1", 15.5, BLEU_FONCE, 14, 6),
        ("Heading 2", 12.5, BLEU, 10, 4),
        ("Heading 3", 11, BLEU, 8, 3),
    ):
        style = doc.styles[nom]
        style.font.name = "Calibri"
        style.font.size = Pt(taille)
        style.font.bold = True
        style.font.color.rgb = couleur
        style.paragraph_format.space_before = Pt(avant)
        style.paragraph_format.space_after = Pt(apres)
        style.paragraph_format.keep_with_next = True
        rPr = style.element.get_or_add_rPr()
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.append(rFonts)
        rFonts.set(qn("w:ascii"), "Calibri")
        rFonts.set(qn("w:hAnsi"), "Calibri")

    for nom in ("List Bullet", "List Number"):
        style = doc.styles[nom]
        style.font.name = "Calibri"
        style.font.size = Pt(10.5)
        style.paragraph_format.space_after = Pt(2)


def configurer_page(doc: Document) -> None:
    """Configure la page A4, les marges et l'en-tête / pied de page."""
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.9)
    section.bottom_margin = Cm(1.7)
    section.left_margin = Cm(2.1)
    section.right_margin = Cm(2.1)
    section.header_distance = Cm(0.9)
    section.footer_distance = Cm(0.8)
    section.different_first_page_header_footer = True

    # En-tête (pages à partir de la page 2).
    entete = section.header
    p = entete.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run(TITRE_COURT)
    run.font.name = "Calibri"
    run.font.size = Pt(8.5)
    run.font.color.rgb = GRIS
    bordures_paragraphe(p, couleur="BFC9D9", taille=4, cote="bottom")

    # Pied de page avec numérotation automatique.
    pied = section.footer
    p = pied.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"{NOM_ETUDIANTS}  •  ENSET Mohammedia  •  Page ")
    run.font.name = "Calibri"
    run.font.size = Pt(8.5)
    run.font.color.rgb = GRIS
    ajouter_champ(p, "PAGE")
    run = p.add_run(" / ")
    run.font.name = "Calibri"
    run.font.size = Pt(8.5)
    run.font.color.rgb = GRIS
    ajouter_champ(p, "NUMPAGES")
    for r in p.runs:
        r.font.name = "Calibri"
        r.font.size = Pt(8.5)
        r.font.color.rgb = GRIS


def ajouter_titre(doc: Document, texte: str, niveau: int = 1) -> None:
    """Ajoute un titre hiérarchisé (apparaît dans la table des matières)."""
    titre = doc.add_heading(texte, level=niveau)
    if niveau == 1:
        bordures_paragraphe(titre, couleur="2E5C9A", taille=6, cote="bottom")
    return titre


def ajouter_paragraphe(doc: Document, texte: str, gras_avant: str | None = None,
                       alignement=None, taille=None, couleur=None, italique=False):
    """Ajoute un paragraphe simple, avec éventuellement un début en gras."""
    p = doc.add_paragraph()
    if alignement is not None:
        p.alignment = alignement
    if gras_avant:
        r = p.add_run(gras_avant)
        r.bold = True
        if taille:
            r.font.size = Pt(taille)
        if couleur:
            r.font.color.rgb = couleur
    r = p.add_run(texte)
    r.italic = italique
    if taille:
        r.font.size = Pt(taille)
    if couleur:
        r.font.color.rgb = couleur
    return p


def ajouter_puces(doc: Document, elements: list[str], numerotee: bool = False) -> None:
    """Ajoute une liste à puces ou numérotée ; le texte entre ** est mis en gras."""
    style = "List Number" if numerotee else "List Bullet"
    for element in elements:
        p = doc.add_paragraph(style=style)
        morceaux = element.split("**")
        for i, morceau in enumerate(morceaux):
            r = p.add_run(morceau)
            r.bold = (i % 2 == 1)


def ajouter_citation(doc: Document, texte: str, couleur_fond="EAF2FB", couleur_bord="2E5C9A") -> None:
    """Ajoute un encadré (formule, idée clé) dans un tableau d'une cellule."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Cm(16.6)
    cell = table.cell(0, 0)
    cell.width = Cm(16.6)
    ombrer_cellule(cell, couleur_fond)
    marges_cellule(cell, haut=110, bas=110, gauche=180, droite=180)
    tcPr = cell._tc.get_or_add_tcPr()
    bordures = OxmlElement("w:tcBorders")
    for cote in ("top", "bottom", "right"):
        b = OxmlElement(f"w:{cote}")
        b.set(qn("w:val"), "nil")
        bordures.append(b)
    gauche = OxmlElement("w:left")
    gauche.set(qn("w:val"), "single")
    gauche.set(qn("w:sz"), "24")
    gauche.set(qn("w:color"), couleur_bord)
    bordures.append(gauche)
    tcPr.append(bordures)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(texte)
    r.font.size = Pt(10.5)
    r.font.color.rgb = BLEU_FONCE
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def ajouter_code(doc: Document, code: str, taille_police: float = 7.9) -> None:
    """Ajoute un bloc de code monospace dans un encadré gris clair."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Cm(16.6)
    cell = table.cell(0, 0)
    cell.width = Cm(16.6)
    ombrer_cellule(cell, "F5F7FA")
    marges_cellule(cell, haut=100, bas=100, gauche=140, droite=100)
    tcPr = cell._tc.get_or_add_tcPr()
    bordures = OxmlElement("w:tcBorders")
    for cote, couleur, taille in (("top", "D7DEE8", 4), ("bottom", "D7DEE8", 4),
                                  ("right", "D7DEE8", 4), ("left", "2E5C9A", 18)):
        b = OxmlElement(f"w:{cote}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), str(taille))
        b.set(qn("w:color"), couleur)
        bordures.append(b)
    tcPr.append(bordures)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    lignes = code.rstrip("\n").split("\n")
    if len(lignes) <= 55:
        table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    for i, ligne in enumerate(lignes):
        if i > 0:
            p.add_run().add_break()
        r = p.add_run(ligne if ligne else " ")
        r.font.name = "Consolas"
        r._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(taille_police)
        r.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def ajouter_legende(doc: Document, texte: str, avant: bool = False) -> None:
    """Ajoute une légende de tableau (au-dessus) ou de figure (en dessous)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if not avant else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4 if not avant else 6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = avant
    r = p.add_run(texte)
    r.italic = True
    r.font.size = Pt(8.8)
    r.font.color.rgb = GRIS


def ajouter_image(doc: Document, chemin: Path, largeur_cm: float, legende: str) -> None:
    """Insère une image centrée suivie de sa légende."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(chemin), width=Cm(largeur_cm))
    ajouter_legende(doc, legende, avant=False)


def ajouter_tableau(doc: Document, entetes: list[str], lignes: list[list[str]],
                    largeurs: list[float], legende: str | None = None,
                    taille_police: float = 9.2, alignements: list[str] | None = None,
                    ligne_surbrillance: int | None = None) -> None:
    """Ajoute un tableau formaté (en-tête bleu, lignes alternées)."""
    if legende:
        ajouter_legende(doc, legende, avant=True)

    table = doc.add_table(rows=1, cols=len(entetes))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Largeurs de colonnes.
    for i, largeur in enumerate(largeurs):
        table.columns[i].width = Cm(largeur)

    # En-tête.
    for i, texte in enumerate(entetes):
        cell = table.rows[0].cells[i]
        cell.width = Cm(largeurs[i])
        ombrer_cellule(cell, "1F3864")
        marges_cellule(cell, haut=70, bas=70)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(texte)
        r.bold = True
        r.font.size = Pt(taille_police)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Lignes de données.
    for idx_ligne, ligne in enumerate(lignes):
        cells = table.add_row().cells
        for i, valeur in enumerate(ligne):
            cell = cells[i]
            cell.width = Cm(largeurs[i])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            marges_cellule(cell, haut=45, bas=45)
            if idx_ligne % 2 == 1:
                ombrer_cellule(cell, "EEF3F9")
            if ligne_surbrillance is not None and idx_ligne == ligne_surbrillance:
                ombrer_cellule(cell, "FFF2CC")
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            align = (alignements[i] if alignements else ("left" if i == 0 else "center"))
            p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT,
                           "center": WD_ALIGN_PARAGRAPH.CENTER,
                           "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
            r = p.add_run(str(valeur))
            r.font.size = Pt(taille_police)
            if i == 0 and idx_ligne != 0:
                r.bold = False

    garder_tableau_ensemble(table)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def saut_de_page(doc: Document) -> None:
    """Insère un saut de page."""
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def garder_tableau_ensemble(table) -> None:
    """Empêche Word de couper un tableau entre deux pages."""
    for ligne in table.rows:
        trPr = ligne._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
    for ligne in table.rows[:-1]:
        for cellule in ligne.cells:
            for p in cellule.paragraphs:
                p.paragraph_format.keep_with_next = True


def extraire_bloc(source: str, debut: str, fin: str) -> str:
    """Extrait une portion du fichier source entre deux marqueurs."""
    indice_debut = source.index(debut)
    indice_fin = source.index(fin, indice_debut)
    return source[indice_debut:indice_fin].rstrip()


def formater_nombre_fr(valeur: float, decimales: int = 2) -> str:
    """Formate un nombre à la française (virgule décimale)."""
    return f"{valeur:.{decimales}f}".replace(".", ",")


# ---------------------------------------------------------------------------
# Construction du document
# ---------------------------------------------------------------------------

def creer_page_de_garde(doc: Document) -> None:
    """Rédige la page de garde."""
    for _ in range(2):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("ENSET — MOHAMMEDIA")
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = BLEU_FONCE

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Filière : GLSID 2 / IIBDCC 2 / CCN 2")
    r.font.size = Pt(11)
    r.font.color.rgb = GRIS

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(42)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("PROJET DE FIN DE MODULE")
    r.bold = True
    r.font.size = Pt(15)
    r.font.color.rgb = BLEU
    r.font.name = "Calibri"

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("Structures de Données")
    r.font.size = Pt(13)
    r.font.color.rgb = GRIS

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(26)
    p.paragraph_format.space_after = Pt(8)
    bordures_paragraphe(p, couleur="2E5C9A", taille=12, cote="top")
    r = p.add_run("Implémentation du Codage de Huffman")
    r.bold = True
    r.font.size = Pt(27)
    r.font.color.rgb = BLEU_FONCE
    bordures_paragraphe(p, couleur="2E5C9A", taille=12, cote="bottom")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    r = p.add_run("Compression de données sans perte en Python")
    r.italic = True
    r.font.size = Pt(13)
    r.font.color.rgb = GRIS

    # Bloc d'informations.
    for _ in range(3):
        doc.add_paragraph().paragraph_format.space_after = Pt(0)

    infos = [
        ("Module", "Structures de Données"),
        ("Encadrante", "Prof. RETAL Sara"),
        ("Réalisé par", "HADDOU Outalha & MALLAL Yassine"),
        ("Année universitaire", "2026 – 2027"),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for etiquette, valeur in infos:
        cells = table.add_row().cells
        cells[0].width = Cm(5.0)
        cells[1].width = Cm(10.0)
        p0 = cells[0].paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p0.paragraph_format.space_after = Pt(5)
        r0 = p0.add_run(etiquette + " :")
        r0.bold = True
        r0.font.size = Pt(11.5)
        r0.font.color.rgb = BLEU_FONCE
        p1 = cells[1].paragraphs[0]
        p1.paragraph_format.space_after = Pt(5)
        r1 = p1.add_run("  " + valeur)
        r1.font.size = Pt(11.5)

    for _ in range(2):
        doc.add_paragraph().paragraph_format.space_after = Pt(0)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Décembre 2026")
    r.font.size = Pt(11)
    r.font.color.rgb = GRIS

    saut_de_page(doc)


def creer_resume_et_sommaire(doc: Document) -> None:
    """Rédige le résumé puis la table des matières."""
    ajouter_titre(doc, "Résumé", niveau=1)
    ajouter_paragraphe(
        doc,
        "Ce rapport présente la conception et l'implémentation complète du codage de Huffman "
        "en langage Python, réalisées dans le cadre du module Structures de Données. Le programme "
        "analyse les fréquences des caractères d'un fichier texte, construit l'arbre de Huffman "
        "à l'aide d'une file de priorité (tas min, module heapq), génère la table des codes "
        "binaires, encode le texte en un flux de bits, le décode à partir de l'arbre et calcule "
        "le taux de compression obtenu. Le travail a été testé sur trois fichiers : l'exemple de "
        "l'énoncé, un texte long avec accents et un texte très répétitif. Sur l'exemple, le flux "
        "binaire passe de 37 octets à 127 bits, soit un gain théorique de 56,76 %. Sur le texte "
        "long de 1 477 caractères, le fichier compressé complet reste 24,39 % plus petit que le "
        "fichier original. Les résultats montrent aussi que l'en-tête contenant l'arbre pénalise "
        "les fichiers très courts : la compression devient avantageuse lorsque le texte est "
        "suffisamment long ou que la distribution des caractères est déséquilibrée."
    )
    ajouter_paragraphe(
        doc,
        "Mots-clés : codage de Huffman, compression sans perte, arbre binaire, tas min, "
        "file de priorité, heapq, Python.",
        gras_avant="",
        italique=True,
        taille=9.8,
        couleur=GRIS,
    )

    saut_de_page(doc)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("Sommaire")
    r.bold = True
    r.font.size = Pt(17)
    r.font.color.rgb = BLEU_FONCE
    bordures_paragraphe(p, couleur="2E5C9A", taille=6, cote="bottom")

    ajouter_table_des_matieres(doc)
    saut_de_page(doc)


def creer_introduction(doc: Document) -> None:
    """Section 1 : introduction."""
    ajouter_titre(doc, "1. Introduction", niveau=1)
    ajouter_paragraphe(
        doc,
        "Le codage de Huffman est un procédé de compression de données sans perte inventé par "
        "David A. Huffman en 1952. Il consiste à représenter chaque caractère d'un texte par un "
        "code binaire dont la longueur dépend de sa fréquence d'apparition : un caractère très "
        "fréquent reçoit un code court, tandis qu'un caractère rare reçoit un code plus long. "
        "Le nombre total de bits nécessaires pour encoder le texte est ainsi réduit par rapport "
        "à un codage classique qui utiliserait huit bits pour chaque caractère."
    )
    ajouter_paragraphe(
        doc,
        "Ce travail entre dans le cadre du projet de fin de module du module Structures de "
        "Données, encadré par la professeure RETAL Sara. Il a été réalisé en binôme par HADDOU "
        "Outalha et MALLAL Yassine. L'objectif est de comprendre le principe du codage de "
        "Huffman, de le programmer entièrement sans bibliothèque de compression toute faite, "
        "puis de vérifier expérimentalement le taux de compression obtenu."
    )
    ajouter_paragraphe(doc, "Les objectifs fixés par l'énoncé sont les suivants :", gras_avant="")
    ajouter_puces(doc, [
        "comprendre le principe du codage de Huffman ;",
        "construire un arbre de Huffman à partir des fréquences des caractères ;",
        "générer les codes binaires associés à chaque symbole ;",
        "implémenter l'encodage d'un texte et le décodage du texte compressé ;",
        "calculer le taux de compression et le gain obtenu ;",
        "tester le programme sur des fichiers réels et présenter une démonstration filmée.",
    ])
    ajouter_paragraphe(
        doc,
        "Le rapport est organisé en sept parties : la section 2 explique le principe de "
        "l'algorithme, la section 3 décrit l'implémentation Python et le format de fichier "
        "compressé, la section 4 détaille l'exemple de l'énoncé avec son arbre et sa table de "
        "codes, la section 5 analyse les taux de compression mesurés, la section 6 présente les "
        "difficultés rencontrées, et la section 7 conclut le travail. Le code source complet "
        "figure en annexe."
    )


def creer_principe(doc: Document) -> None:
    """Section 2 : principe du codage de Huffman."""
    ajouter_titre(doc, "2. Principe du codage de Huffman", niveau=1)

    ajouter_titre(doc, "2.1. Idée générale", niveau=2)
    ajouter_paragraphe(
        doc,
        "Dans un texte ordinaire, certains caractères apparaissent beaucoup plus souvent que "
        "d'autres : en français, la lettre e, l'espace et la lettre s sont très fréquents, alors "
        "que des lettres comme x, z ou q sont rares. Un codage à longueur fixe (comme l'ASCII, "
        "huit bits par caractère) gaspille donc des bits en donnant la même taille à tous les "
        "caractères. Le codage de Huffman remplace cette longueur fixe par une longueur "
        "variable : plus un caractère est fréquent, plus son code est court."
    )
    ajouter_paragraphe(
        doc,
        "Les codes produits sont des codes préfixes : aucun code n'est le préfixe d'un autre "
        "code. Cette propriété est essentielle car elle garantit que le décodage est unique : "
        "en lisant le flux binaire de gauche à droite, on sait toujours où se termine le code "
        "d'un caractère, sans avoir besoin d'un séparateur. Le texte décodé est strictement "
        "identique au texte original : la compression est dite sans perte."
    )
    ajouter_citation(
        doc,
        "Principe clé : les caractères fréquents reçoivent des codes courts et les caractères "
        "rares des codes longs. Le code de chaque caractère est le chemin qui va de la racine "
        "de l'arbre jusqu'à lui : 0 pour une branche gauche, 1 pour une branche droite."
    )

    ajouter_titre(doc, "2.2. Étapes de l'algorithme", niveau=2)
    ajouter_paragraphe(doc, "La construction et l'utilisation du code se déroulent en six étapes :")
    ajouter_puces(doc, [
        "**Analyser les fréquences** : parcourir le texte et compter le nombre d'apparitions "
        "de chaque caractère (espaces, ponctuation et accents compris).",
        "**Initialiser une forêt d'arbres** : créer une feuille pour chaque caractère, dont le "
        "poids est sa fréquence, puis placer toutes ces feuilles dans une file de priorité "
        "(tas min) ordonnée par poids croissant.",
        "**Fusionner** : extraire les deux arbres de plus faible poids, créer un nœud parent "
        "dont le poids est la somme des deux poids, puis réinsérer ce parent dans le tas. "
        "Répéter jusqu'à ce qu'il ne reste qu'un seul arbre : c'est l'arbre de Huffman.",
        "**Générer les codes** : parcourir l'arbre depuis la racine jusqu'aux feuilles. Un "
        "déplacement vers l'enfant gauche ajoute un 0, un déplacement vers l'enfant droit "
        "ajoute un 1. Le chemin d'une feuille donne le code de son caractère.",
        "**Encoder** : remplacer chaque caractère du texte par son code binaire et concaténer "
        "les codes pour obtenir le flux binaire compressé.",
        "**Décoder** : lire le flux bit par bit en descendant dans l'arbre (0 à gauche, 1 à "
        "droite) ; dès qu'une feuille est atteinte, écrire le caractère et revenir à la racine.",
    ])
    ajouter_paragraphe(
        doc,
        "Lorsque plusieurs arbres ont le même poids, l'énoncé rappelle que le choix est "
        "arbitraire : plusieurs arbres valides peuvent être obtenus pour un même texte, et donc "
        "plusieurs tables de codes différentes. Le taux de compression reste cependant le même, "
        "car la longueur moyenne des codes ne change pas. Dans notre programme, ce choix est "
        "rendu déterministe grâce à un compteur d'insertion dans le tas."
    )

    ajouter_image(
        doc,
        DOSSIER_IMAGES / "schema_algorithme.png",
        16.6,
        "Figure 1 — Schéma du fonctionnement du codage de Huffman, de l'analyse des fréquences "
        "jusqu'au décodage.",
    )

    ajouter_titre(doc, "2.3. Complexité de l'algorithme", niveau=2)
    ajouter_paragraphe(
        doc,
        "Soit n le nombre de caractères du texte et k le nombre de symboles distincts. Le "
        "comptage des fréquences s'effectue en O(n). La construction de l'arbre réalise k - 1 "
        "fusions, chacune coûtant O(log k) dans le tas, soit O(k log k) au total. La génération "
        "des codes parcourt l'arbre une seule fois en O(k). L'encodage est linéaire en O(n) "
        "grâce à la table des codes, et le décodage est linéaire en fonction du nombre de bits "
        "produits. La mémoire utilisée est O(k). Cette complexité rend l'algorithme très "
        "rapide, même sur de gros fichiers."
    )


def creer_implementation(doc: Document, source: str) -> None:
    """Section 3 : implémentation Python et format de fichier."""
    ajouter_titre(doc, "3. Implémentation en Python", niveau=1)

    ajouter_titre(doc, "3.1. Organisation du programme et structures de données", niveau=2)
    ajouter_paragraphe(
        doc,
        "Le programme complet est contenu dans le fichier huffman.py. Il est décomposé en "
        "fonctions courtes et commentées, conformément aux consignes. Aucune bibliothèque de "
        "compression n'est utilisée : seuls les modules standard json, heapq, os et sys sont "
        "importés. Le tableau ci-dessous récapitule les principales fonctions du programme."
    )

    ajouter_tableau(
        doc,
        ["Fonction", "Rôle", "Complexité"],
        [
            ["analyser_frequences", "Compter les occurrences de chaque caractère du texte", "O(n)"],
            ["construire_arbre", "Construire l'arbre de Huffman avec un tas min (heapq)", "O(k log k)"],
            ["generer_codes", "Produire la table caractère → code par parcours de l'arbre", "O(k)"],
            ["encoder", "Remplacer chaque caractère par son code binaire", "O(n)"],
            ["decoder", "Reconstruire le texte en parcourant l'arbre bit par bit", "O(nombre de bits)"],
            ["bits_vers_octets / octets_vers_bits", "Convertir le flux de bits en octets et inversement", "O(nombre de bits)"],
            ["sauvegarder_compresse / charger_compresse", "Écrire et relire un fichier .huff (en-tête + arbre + données)", "O(taille du fichier)"],
            ["calculer_taux", "Calculer le taux de compression et le gain", "O(1)"],
        ],
        [4.6, 9.6, 2.4],
        legende="Tableau 1 — Principales fonctions du programme huffman.py.",
        taille_police=8.8,
        alignements=["left", "left", "center"],
    )

    ajouter_paragraphe(
        doc,
        "Un nœud de l'arbre est représenté par la classe Noeud (dataclass) qui contient le "
        "caractère (uniquement pour une feuille), la fréquence, l'enfant gauche et l'enfant "
        "droit. La propriété est_feuille indique si le nœud n'a aucun enfant. Les fréquences "
        "sont stockées dans un dictionnaire caractère → nombre : c'est l'équivalent d'un "
        "tableau de 256 cases pour l'ASCII, mais il fonctionne aussi avec les caractères "
        "Unicode (accents, symboles, etc.)."
    )
    ajouter_paragraphe(
        doc,
        "La construction de l'arbre repose sur le module heapq de Python. Le tas contient des "
        "triplets (fréquence, ordre, noeud) : le compteur ordre est unique et évite de comparer "
        "deux objets Noeud lorsque les fréquences sont égales. À chaque itération, les deux "
        "plus petits poids sont extraits, fusionnés, puis réinsérés jusqu'à obtenir la racine."
    )

    code_arbre = extraire_bloc(
        source,
        "    if not frequences:\n        return None\n\n    tas: List[Tuple[int, int, Noeud]] = []",
        "# ============================================================================\n# 4. GÉNÉRATION DE LA TABLE DES CODES",
    )
    ajouter_legende(
        doc,
        "Extrait 1 — Corps de la fonction construire_arbre : construction de l'arbre de "
        "Huffman à l'aide du tas min (heapq).",
        avant=True,
    )
    ajouter_code(doc, code_arbre, taille_police=7.7)

    ajouter_paragraphe(
        doc,
        "Une fois l'arbre construit, la fonction generer_codes le parcourt une seule fois en "
        "profondeur et construit un dictionnaire caractère → code. C'est l'amélioration "
        "demandée dans l'énoncé : au lieu de rechercher chaque caractère dans l'arbre à chaque "
        "apparition, l'encodage se contente de lire la table, ce qui le rend linéaire. Le "
        "décodage, lui, parcourt l'arbre bit par bit comme l'illustre l'extrait suivant."
    )
    code_decoder = extraire_bloc(
        source,
        "    if arbre is None or not bits:\n        return \"\"\n\n    # Arbre réduit à une seule feuille",
        "# ============================================================================\n# 6. CONVERSION BITS",
    )
    ajouter_legende(
        doc,
        "Extrait 2 — Corps de la fonction decoder : décodage d'un flux binaire par parcours "
        "de l'arbre de Huffman.",
        avant=True,
    )
    ajouter_code(doc, code_decoder, taille_police=7.7)

    ajouter_titre(doc, "3.2. Format du fichier compressé .huff", niveau=2)
    ajouter_paragraphe(
        doc,
        "Pour que le décodage fonctionne à partir du seul fichier compressé, sans conserver le "
        "texte original, il faut enregistrer l'arbre avec les données. Le programme utilise un "
        "format binaire simple dont l'en-tête est lisible :"
    )
    ajouter_code(
        doc,
        "HUFF1\n"
        "<longueur du JSON de l'arbre>\n"
        "<arbre sérialisé en JSON : feuille = caractère, nœud interne = [gauche, droite]>\n"
        "<nombre exact de bits du flux>\n"
        "<octets compressés (bits regroupés par paquets de 8)>"
    )
    ajouter_paragraphe(
        doc,
        "Le flux binaire n'a pas forcément une longueur multiple de 8 : le dernier octet est "
        "donc complété par des zéros de bourrage. Le nombre exact de bits valides est stocké "
        "dans l'en-tête afin de supprimer ces zéros lors de la lecture. L'arbre est sérialisé "
        "récursivement en JSON, ce qui permet de le reconstruire à l'identique au décodage. "
        "L'export Graphviz (.dot) de l'arbre est également disponible via la commande dot."
    )

    ajouter_titre(doc, "3.3. Utilisation en ligne de commande et tests", niveau=2)
    ajouter_paragraphe(doc, "Le programme s'utilise simplement depuis un terminal :")
    ajouter_code(
        doc,
        "python huffman.py demo\n"
        "python huffman.py encoder exemples/texte_long.txt resultats/texte_long.huff\n"
        "python huffman.py decoder resultats/texte_long.huff resultats/texte_long_decode.txt\n"
        "python huffman.py dot exemples/texte_long.txt resultats/arbre.dot\n"
        "python -m unittest test_huffman -v"
    )
    ajouter_paragraphe(
        doc,
        "La commande demo affiche les fréquences, l'arbre sous forme indentée, la table des "
        "codes, le flux binaire, le texte décodé et le bilan de compression de l'exemple de "
        "l'énoncé. Les commandes encoder et decoder écrivent respectivement un fichier .huff "
        "et le fichier texte reconstruit. Enfin, le fichier test_huffman.py contient huit tests "
        "automatisés (aller-retour sur plusieurs textes, codes sans préfixe, longueur du flux, "
        "fichier compressé, fichier invalide, calcul du taux, texte vide) ; ils sont tous "
        "validés (Ran 8 tests — OK)."
    )


def creer_exemple(doc: Document, stats_exemple: dict) -> None:
    """Section 4 : exemple détaillé de l'énoncé."""
    ajouter_titre(doc, "4. Exemple détaillé : « je veux et j'exige d'exquises excuses »", niveau=1)
    ajouter_paragraphe(
        doc,
        "Reprenons l'exemple proposé dans l'énoncé : le texte « je veux et j'exige d'exquises "
        "excuses ». Il contient 37 caractères, dont 14 symboles distincts (les lettres, "
        "l'espace et l'apostrophe). Toutes les étapes de l'algorithme sont détaillées "
        "ci-dessous sur cet exemple."
    )

    ajouter_titre(doc, "4.1. Analyse des fréquences", niveau=2)
    frequences = stats_exemple["frequences"]
    items = list(frequences.items())
    moitie = (len(items) + 1) // 2
    lignes_freq = []
    for i in range(moitie):
        gauche = items[i]
        droite = items[i + moitie] if i + moitie < len(items) else ("", "")
        def afficher(car):
            if car == " ":
                return "espace"
            if car == "'":
                return "apostrophe (')"
            return car
        lignes_freq.append([
            afficher(gauche[0]), str(gauche[1]) if gauche[0] else "",
            afficher(droite[0]) if droite[0] else "", str(droite[1]) if droite[0] else "",
        ])
    ajouter_tableau(
        doc,
        ["Caractère", "Fréquence", "Caractère", "Fréquence"],
        lignes_freq,
        [4.4, 3.9, 4.4, 3.9],
        legende="Tableau 2 — Fréquences des caractères de l'exemple (triées par fréquence décroissante).",
        taille_police=9.0,
    )
    ajouter_paragraphe(
        doc,
        "La lettre e est de loin la plus fréquente (9 occurrences), suivie de l'espace (5), "
        "de s et x (4), puis de u (3). Les lettres c, d, g, q, t et v n'apparaissent qu'une "
        "seule fois : ce sont elles qui recevront les codes les plus longs."
    )

    ajouter_titre(doc, "4.2. Arbre de Huffman obtenu", niveau=2)
    ajouter_paragraphe(
        doc,
        "À partir de ces fréquences, le programme construit l'arbre ci-dessous. Les nœuds "
        "internes (cercles bleus) portent la somme des fréquences de leurs descendants ; les "
        "feuilles (encadrés verts) contiennent le caractère, sa fréquence et son code binaire. "
        "La fréquence totale à la racine est bien égale à 37."
    )
    ajouter_image(
        doc,
        DOSSIER_IMAGES / "arbre_huffman.png",
        16.8,
        "Figure 2 — Arbre de Huffman de l'exemple. 0 correspond à la branche gauche et 1 à la "
        "branche droite ; chaque feuille indique le caractère (esp = espace), sa fréquence et "
        "son code binaire.",
    )
    ajouter_titre(doc, "4.3. Table des codes de Huffman", niveau=2)
    codes = stats_exemple["codes"]
    lignes_codes = []
    for car, code in codes.items():
        affichage = "espace" if car == " " else ("apostrophe (')" if car == "'" else car)
        lignes_codes.append([affichage, str(frequences[car]), code, str(len(code))])
    lignes_codes.sort(key=lambda ligne: (int(ligne[1]), ligne[2]))
    lignes_codes.reverse()
    ajouter_tableau(
        doc,
        ["Caractère", "Fréquence", "Code binaire", "Longueur (bits)"],
        lignes_codes,
        [5.2, 3.6, 4.6, 3.2],
        legende="Tableau 3 — Table des codes de Huffman de l'exemple.",
        taille_police=8.8,
    )
    ajouter_paragraphe(
        doc,
        "On vérifie que le code est bien un code préfixe : par exemple, le code de e (10) "
        "n'est le début d'aucun autre code, et aucun code n'est le début d'un autre. La "
        "longueur des codes varie de 2 bits pour e à 5 bits pour les caractères les moins "
        "fréquents, ce qui est l'objectif même de la méthode."
    )

    ajouter_titre(doc, "4.4. Encodage, flux binaire et décodage", niveau=2)
    ajouter_paragraphe(
        doc,
        "L'encodage consiste à remplacer chaque caractère par son code. Pour le début du "
        "texte « je veux… », on obtient : j → 0100, e → 10, espace → 110, v → 01111, "
        "e → 10, u → 1110, x → 000. La concaténation de ces codes donne le début du flux : "
        "0100 10 110 01111 10 1110 000…"
    )
    bits_exemple = (
        "01001011001111101110000110100111011001000010100000011011001011001011001010000"
        "01101111000111111101111110100000101011101111101111"
    )
    lignes_bits = [bits_exemple[i:i + 44] for i in range(0, len(bits_exemple), 44)]
    ajouter_code(doc, "\n".join(lignes_bits), taille_police=8.0)
    ajouter_legende(
        doc,
        "Flux binaire complet de l'exemple (127 bits), regroupé en lignes pour la lisibilité.",
        avant=False,
    )
    ajouter_paragraphe(
        doc,
        "Pour le décodage, on repart de la racine et on lit les bits un par un. Les quatre "
        "premiers bits 0100 mènent à la feuille j : on écrit j puis on revient à la racine. "
        "Les bits suivants 10 mènent à e, puis 110 mène à l'espace, et ainsi de suite jusqu'à "
        "la fin du flux. Le programme retrouve exactement "
        "« je veux et j'exige d'exquises excuses » : la vérification affiche OK (texte "
        "identique). Le flux binaire compte 127 bits, soit 16 octets une fois regroupé en "
        "paquets de 8 bits."
    )


def creer_analyse_compression(doc: Document, stats: list[dict]) -> None:
    """Section 5 : analyse du taux de compression."""
    ajouter_titre(doc, "5. Analyse du taux de compression", niveau=1)

    ajouter_titre(doc, "5.1. Définitions et formules", niveau=2)
    ajouter_paragraphe(
        doc,
        "Conformément à l'énoncé, le taux de compression et le gain sont définis par :",
    )
    ajouter_citation(
        doc,
        "Taux de compression = taille compressée / taille originale\n"
        "Gain = 1 − Taux          (exprimé en pourcentage : Gain × 100)",
    )
    ajouter_paragraphe(
        doc,
        "Un taux inférieur à 1 (ou un gain positif) signifie que le fichier compressé est plus "
        "petit que l'original. Nous mesurons ce taux de deux manières complémentaires :",
    )
    ajouter_puces(doc, [
        "**Flux binaire seul** : on compare le nombre d'octets du flux de bits (127 bits = "
        "16 octets, en arrondissant à l'octet supérieur) à la taille du fichier texte "
        "original. Cette mesure évalue la qualité du code de Huffman lui-même.",
        "**Fichier .huff complet** : on compare la taille réelle du fichier compressé sur le "
        "disque, en-tête et arbre sérialisé compris, à la taille du fichier original. C'est "
        "la mesure réelle de ce que l'utilisateur gagne.",
    ])
    ajouter_paragraphe(
        doc,
        "Les tailles originales sont les tailles réelles des fichiers .txt encodés en UTF-8. "
        "Pour l'exemple et le texte répétitif (caractères ASCII), un caractère occupe un octet. "
        "Pour le texte long, les lettres accentuées (é, è, à, ç, œ…) occupent deux octets en "
        "UTF-8 ; c'est pourquoi 1 477 caractères correspondent à 1 513 octets."
    )

    ajouter_titre(doc, "5.2. Résultats expérimentaux", niveau=2)
    noms_fichiers = {
        "exemple": "exemple.txt",
        "texte_long": "texte_long.txt",
        "texte_repete": "texte_repete.txt",
    }
    lignes_taille = []
    lignes_taux = []
    for stat in stats:
        lignes_taille.append([
            noms_fichiers[stat["nom"]],
            str(stat["caracteres"]),
            str(stat["taille_originale_octets"]),
            str(stat["symboles_distincts"]),
            str(stat["bits"]),
            str(stat["taille_flux_octets"]),
            str(stat["entete_octets"]),
            str(stat["taille_huff_octets"]),
        ])
        lignes_taux.append([
            noms_fichiers[stat["nom"]],
            formater_nombre_fr(stat["taux_flux"], 4),
            formater_nombre_fr(stat["gain_flux"] * 100, 2) + " %",
            formater_nombre_fr(stat["taux_fichier"], 4),
            formater_nombre_fr(stat["gain_fichier"] * 100, 2) + " %",
            formater_nombre_fr(stat["longueur_moyenne_code"], 2),
        ])

    ajouter_tableau(
        doc,
        ["Fichier", "Caract.", "Original (o)", "Symboles", "Flux (bits)", "Flux (o)",
         "En-tête (o)", ".huff (o)"],
        lignes_taille,
        [2.7, 1.6, 2.0, 1.8, 2.1, 1.7, 2.0, 2.0],
        legende="Tableau 4 — Tailles mesurées pour les trois fichiers de test. « En-tête » "
                "désigne tout ce qui précède les données compressées (arbre JSON, longueurs, magic).",
        taille_police=8.4,
    )
    ajouter_tableau(
        doc,
        ["Fichier", "Taux flux", "Gain flux", "Taux fichier", "Gain fichier", "Long. moyenne (bits/car.)"],
        lignes_taux,
        [2.9, 2.4, 2.5, 2.5, 2.7, 3.4],
        legende="Tableau 5 — Taux et gains de compression calculés par le programme.",
        taille_police=8.6,
    )
    ajouter_image(
        doc,
        DOSSIER_IMAGES / "comparaison_gains.png",
        16.3,
        "Figure 3 — Comparaison des gains : flux binaire seul (à gauche) et fichier .huff "
        "complet avec en-tête (à droite).",
    )

    ajouter_titre(doc, "5.3. Interprétation des résultats", niveau=2)
    ex = next(s for s in stats if s["nom"] == "exemple")
    lg = next(s for s in stats if s["nom"] == "texte_long")
    rp = next(s for s in stats if s["nom"] == "texte_repete")

    ajouter_puces(doc, [
        "**Exemple de l'énoncé** : le flux binaire de 127 bits (16 octets) représente "
        f"{formater_nombre_fr(ex['taux_flux'] * 100, 2)} % de la taille originale (37 octets), "
        f"soit un gain théorique de {formater_nombre_fr(ex['gain_flux'] * 100, 2)} %. En "
        f"revanche, le fichier .huff complet pèse {ex['taille_huff_octets']} octets, dont "
        f"{ex['entete_octets']} octets d'en-tête, soit beaucoup plus que le texte original : "
        "sur un texte aussi court, le coût de stockage de l'arbre est largement supérieur au "
        "gain apporté par les codes.",
        f"**Texte long** : avec {lg['caracteres']} caractères et {lg['symboles_distincts']} "
        f"symboles distincts, le flux binaire fait {lg['bits']} bits, soit "
        f"{lg['taille_flux_octets']} octets, pour une longueur moyenne de "
        f"{formater_nombre_fr(lg['longueur_moyenne_code'], 2)} bits par caractère (contre 8 "
        "bits en ASCII). Le gain sur le flux seul est de "
        f"{formater_nombre_fr(lg['gain_flux'] * 100, 2)} %. Même en tenant compte de l'en-tête "
        f"de {lg['entete_octets']} octets, le fichier .huff complet "
        f"({lg['taille_huff_octets']} octets) reste "
        f"{formater_nombre_fr(lg['gain_fichier'] * 100, 2)} % plus petit que le fichier "
        "original.",
        f"**Texte répétitif** : ce fichier ne contient que {rp['symboles_distincts']} symboles "
        "distincts et une distribution très déséquilibrée. Le gain sur le flux atteint "
        f"{formater_nombre_fr(rp['gain_flux'] * 100, 2)} % et le gain réel du fichier complet "
        f"{formater_nombre_fr(rp['gain_fichier'] * 100, 2)} %. C'est le cas où Huffman est le "
        "plus efficace : les caractères très fréquents reçoivent des codes très courts.",
    ])
    ajouter_paragraphe(
        doc,
        "Ces résultats confirment deux propriétés importantes du codage de Huffman. D'une part, "
        "le gain dépend de la distribution des caractères : plus elle est déséquilibrée, plus "
        "les codes moyens sont courts. D'autre part, le gain dépend de la taille du fichier : "
        "l'en-tête qui décrit l'arbre est un coût fixe, amorti sur les grands fichiers mais "
        "pénalisant pour les petits. Dans notre format, l'arbre est stocké en JSON, ce qui est "
        "simple et lisible mais relativement volumineux (342 octets pour le texte long) ; une "
        "sérialisation plus compacte ou un arbre canonique réduirait encore la taille du "
        "fichier compressé."
    )


def creer_difficultes(doc: Document) -> None:
    """Section 6 : difficultés rencontrées."""
    ajouter_titre(doc, "6. Difficultés rencontrées et solutions", niveau=1)
    ajouter_paragraphe(
        doc,
        "La réalisation de ce projet nous a confrontés à plusieurs difficultés techniques et "
        "méthodologiques. Voici les principales, avec la solution retenue :"
    )
    difficultes = [
        ("Égalité des fréquences dans le tas min.",
         "Avec heapq, les éléments du tas sont comparés entre eux. En utilisant des tuples "
         "(fréquence, noeud), Python compare les objets Noeud lorsque deux fréquences sont "
         "égales, ce qui provoque une erreur. Nous avons ajouté un compteur unique : le tas "
         "contient des triplets (fréquence, ordre_creation, noeud), ce qui garantit un ordre "
         "total et un comportement reproductible."),
        ("Gestion des caractères spéciaux et des accents.",
         "Les espaces, apostrophes, signes de ponctuation, retours à la ligne et lettres "
         "accentuées devaient être comptés et affichés correctement. Nous avons utilisé des "
         "dictionnaires Python (qui gèrent l'Unicode) plutôt qu'un tableau limité à 256 cases, "
         "et imposé l'encodage UTF-8 à la lecture et à l'écriture des fichiers. Un format "
         "d'affichage lisible a été prévu pour l'espace et l'apostrophe."),
        ("Cas particuliers : texte vide et texte composé d'un seul symbole.",
         "Un texte vide ne produit aucun arbre, et un texte contenant un seul caractère répété "
         "crée un arbre réduit à une feuille. Dans ce dernier cas, le parcours classique ne "
         "fonctionne pas (le nœud n'a pas d'enfant). Nous avons attribué le code 0 à ce "
         "caractère et adapté le décodage pour qu'il restitue le bon nombre de caractères."),
        ("Passage des bits aux octets et bits de bourrage.",
         "Un flux de 127 bits ne remplit pas un nombre entier d'octets. Nous complétons le "
         "dernier octet par des zéros, mais il faut savoir combien de bits sont réels pour ne "
         "pas décoder ces zéros. Le nombre exact de bits est donc enregistré dans l'en-tête du "
         "fichier .huff et relu au décodage."),
        ("Décodage à partir du seul fichier compressé.",
         "Pour décoder un fichier sans disposer du texte original, il faut connaître l'arbre. "
         "Nous avons conçu une sérialisation récursive de l'arbre en JSON (une feuille devient "
         "son caractère, un nœud interne devient [gauche, droite]) et un format de fichier "
         "avec en-tête. Cela permet de relire l'arbre à l'identique et de vérifier que le "
         "texte décodé est identique à l'original."),
        ("Mesure du taux de compression et en-tête.",
         "Au début, nous ne comprenions pas pourquoi le taux du petit exemple semblait "
         "mauvais. En analysant les tailles, nous avons compris que l'en-tête contenant l'arbre "
         "était plus grand que le texte compressé lui-même. Nous avons donc distingué le taux "
         "du flux binaire seul et le taux du fichier complet, et expliqué leurs différences "
         "dans le rapport."),
        ("Efficacité de l'encodage.",
         "Rechercher le code de chaque caractère dans l'arbre à chaque occurrence aurait été "
         "coûteux. Comme le suggère l'énoncé, nous générons d'abord la table des codes en "
         "parcourant l'arbre une seule fois ; l'encodage se contente ensuite de lire cette "
         "table, ce qui le rend linéaire en la taille du texte."),
    ]
    for i, (titre, texte) in enumerate(difficultes, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(f"{i}. {titre}")
        r.bold = True
        r.font.color.rgb = BLEU_FONCE
        p2 = doc.add_paragraph(texte)
        p2.paragraph_format.left_indent = Cm(0.5)
        p2.paragraph_format.space_after = Pt(4)


def creer_conclusion(doc: Document) -> None:
    """Section 7 : conclusion et perspectives."""
    ajouter_titre(doc, "7. Conclusion et perspectives", niveau=1)
    ajouter_paragraphe(
        doc,
        "Ce projet nous a permis de comprendre en profondeur le codage de Huffman et de le "
        "mettre en œuvre entièrement en Python. Nous avons implémenté l'analyse des "
        "fréquences, la construction de l'arbre à l'aide d'un tas min, la génération de la "
        "table des codes, l'encodage en flux binaire, le décodage par parcours de l'arbre "
        "ainsi que le calcul du taux de compression. Le programme fonctionne en ligne de "
        "commande, gère les caractères spéciaux et les accents, et tous les tests de "
        "validation (décodage identique à l'original) ont réussi."
    )
    ajouter_paragraphe(
        doc,
        "Les expériences montrent que le codage de Huffman est particulièrement efficace "
        "lorsque le texte est long et que la distribution des caractères est déséquilibrée : "
        "sur le texte long et sur le texte répétitif, le fichier compressé complet est "
        "respectivement 24,39 % et 42,81 % plus petit que l'original. Le projet illustre "
        "aussi l'importance des structures de données : le tas min permet une construction "
        "efficace de l'arbre, et la table des codes rend l'encodage linéaire."
    )
    ajouter_paragraphe(doc, "Plusieurs perspectives d'amélioration sont envisageables :")
    ajouter_puces(doc, [
        "**Compacter l'en-tête** en utilisant un codage canonique des codes ou une "
        "sérialisation binaire de l'arbre, pour réduire le coût sur les petits fichiers ;",
        "**Combiner Huffman avec d'autres méthodes** (par exemple RLE ou LZ77) pour mieux "
        "exploiter les répétitions, ou comparer avec le codage de Shannon-Fano ;",
        "**Ajouter une interface graphique** ou une visualisation interactive de l'arbre "
        "(nous avons déjà prévu un export Graphviz au format .dot) ;",
        "**Compresser directement des fichiers binaires** en travaillant sur les octets "
        "plutôt que sur les caractères Unicode.",
    ])
    ajouter_paragraphe(
        doc,
        "En conclusion, les objectifs du projet sont atteints : le codage de Huffman est "
        "implémenté, testé, expliqué et illustré par une vidéo de démonstration de moins de "
        "deux minutes. Ce travail nous a aussi appris à rédiger un rapport technique, à "
        "mesurer les performances d'un algorithme et à travailler en binôme.",
        gras_avant="",
    )


def creer_references(doc: Document) -> None:
    """Section 8 : références et ressources utilisées."""
    ajouter_titre(doc, "8. Références", niveau=1)
    references = [
        "RETAL Sara, Énoncé du projet de fin de module « Implémentation du codage de "
        "Huffman », module Structures de Données, ENSET Mohammedia, 2026.",
        "RETAL Sara, Cours de Structures de Données (arbres binaires, files de priorité et "
        "tas), ENSET Mohammedia.",
        "David A. Huffman, « A Method for the Construction of Minimum-Redundancy Codes », "
        "Proceedings of the IRE, vol. 40, n° 9, p. 1098-1101, 1952.",
        "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest et Clifford Stein, "
        "Introduction to Algorithms, 4e éd., MIT Press, 2022 (chapitres sur les tas et le "
        "codage de Huffman).",
        "Documentation officielle Python, « heapq — Algorithmes de tas (file de priorité) », "
        "https://docs.python.org/fr/3/library/heapq.html (consulté en décembre 2026).",
        "Documentation officielle Python, « json — Encodeur et décodeur JSON », "
        "https://docs.python.org/fr/3/library/json.html (consulté en décembre 2026).",
        "Wikipédia, « Codage de Huffman », https://fr.wikipedia.org/wiki/Codage_de_Huffman "
        "(consulté en décembre 2026).",
        "Documentation Matplotlib, https://matplotlib.org/ (utilisée pour générer les "
        "figures du rapport).",
        "Assistant IA DeepSeek (via OpenCode), utilisé comme aide à la génération du code, "
        "aux tests et à la rédaction du rapport ; l'ensemble du contenu a été relu, compris "
        "et validé par les deux auteurs.",
    ]
    for i, ref in enumerate(references, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.7)
        p.paragraph_format.first_line_indent = Cm(-0.7)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(f"[{i}]  ")
        r.bold = True
        r.font.size = Pt(9.8)
        r2 = p.add_run(ref)
        r2.font.size = Pt(9.8)


def creer_annexe_code(doc: Document, source: str) -> None:
    """Annexe A : listing complet du code source."""
    saut_de_page(doc)
    ajouter_titre(doc, "Annexe A — Code Python complet (huffman.py)", niveau=1)
    ajouter_paragraphe(
        doc,
        "Le listing ci-dessous est celui du fichier huffman.py livré avec le projet. Le code "
        "est commenté, décomposé en fonctions et ne dépend d'aucune bibliothèque externe de "
        "compression.",
        taille=9.5,
    )
    lignes = source.splitlines()
    for ligne in lignes:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = Pt(8.4)
        pf.left_indent = Cm(0.1)
        r = p.add_run(ligne if ligne else " ")
        r.font.name = "Consolas"
        r._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(7.0)
        r.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)


def creer_annexe_organisation(doc: Document) -> None:
    """Annexe B : organisation des fichiers livrés."""
    saut_de_page(doc)
    ajouter_titre(doc, "Annexe B — Organisation des fichiers livrés", niveau=1)
    ajouter_tableau(
        doc,
        ["Fichier / dossier", "Description"],
        [
            ["huffman.py", "Programme principal : analyse, arbre, codes, encodage, décodage, taux, CLI."],
            ["test_huffman.py", "Huit tests unitaires automatisés (module unittest)."],
            ["exemples/", "Fichiers texte d'entrée : exemple.txt, texte_long.txt, texte_repete.txt."],
            ["resultats/", "Fichiers .huff générés, textes décodés, arbres .dot et statistiques.json."],
            ["rapport/", "Rapport final en DOCX et PDF, ainsi que ses figures (dossier images/)."],
            ["tools/", "Scripts de génération des résultats, des figures et du rapport."],
            ["SCRIPT_VIDEO.md", "Scripts de la vidéo de démonstration (HADDOU Outalha et MALLAL Yassine)."],
            ["README.md", "Guide rapide d'installation, d'utilisation et de régénération."],
        ],
        [4.2, 12.4],
        taille_police=8.8,
        alignements=["left", "left"],
    )


def construire_document() -> None:
    """Construit le document Word complet."""
    with open(FICHIER_STATS, encoding="utf-8") as fichier:
        stats = json.load(fichier)
    source = FICHIER_SOURCE.read_text(encoding="utf-8")
    stats_exemple = next(s for s in stats if s["nom"] == "exemple")

    doc = Document()
    configurer_styles(doc)
    configurer_page(doc)
    mettre_a_jour_champs_ruban(doc.settings.element)

    # Propriétés du document.
    doc.core_properties.title = "Implémentation du Codage de Huffman"
    doc.core_properties.author = "HADDOU Outalha & MALLAL Yassine"
    doc.core_properties.subject = "Projet de fin de module - Structures de Données - ENSET Mohammedia"

    creer_page_de_garde(doc)
    creer_resume_et_sommaire(doc)
    creer_introduction(doc)
    creer_principe(doc)
    creer_implementation(doc, source)
    creer_exemple(doc, stats_exemple)
    creer_analyse_compression(doc, stats)
    creer_difficultes(doc)
    creer_conclusion(doc)
    creer_references(doc)
    creer_annexe_code(doc, source)
    creer_annexe_organisation(doc)

    DOSSIER_RAPPORT.mkdir(parents=True, exist_ok=True)
    doc.save(CHEMIN_DOCX)
    print("DOCX généré :", CHEMIN_DOCX)


def convertir_en_pdf() -> None:
    """Convertit le DOCX en PDF avec Microsoft Word (automatisation COM)."""
    script = r"""
$ErrorActionPreference = 'Stop'
$cheminDocx = '%s'
$cheminPdf = '%s'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $word.Documents.Open($cheminDocx)
try {
    $doc.Fields.Update() | Out-Null
    if ($doc.TablesOfContents.Count -gt 0) {
        $doc.TablesOfContents.Item(1).Update()
    }
    $doc.Repaginate()
    $doc.Save()
    $doc.ExportAsFixedFormat($cheminPdf, 17)
} finally {
    $doc.Close($false)
    $word.Quit()
}
Write-Output 'PDF_OK'
""" % (str(CHEMIN_DOCX), str(CHEMIN_PDF))

    with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False, encoding="utf-8") as fichier:
        fichier.write(script)
        chemin_script = fichier.name

    try:
        resultat = subprocess.run(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", chemin_script],
            capture_output=True, text=True, timeout=240,
        )
        if resultat.returncode != 0 or "PDF_OK" not in resultat.stdout:
            raise RuntimeError(
                "Échec de la conversion PDF via Word.\n"
                f"Sortie : {resultat.stdout}\nErreur : {resultat.stderr}"
            )
        print("PDF généré :", CHEMIN_PDF)
    finally:
        try:
            os.remove(chemin_script)
        except OSError:
            pass


if __name__ == "__main__":
    construire_document()
    convertir_en_pdf()
