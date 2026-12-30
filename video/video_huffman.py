#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vidéo de démonstration du projet Huffman réalisée avec Manim Community.

Durée : 2 minutes maximum (1 min 56 s). La vidéo finale est volontairement
SANS SON : les deux étudiants enregistrent leur propre commentaire par-dessus
en suivant le découpage de video/minutage.json ou SCRIPT_VIDEO.md.
Deux intervenants :
  - HADDOU Outalha : introduction, principe, construction de l'arbre ;
  - MALAL Yassine : table des codes, encodage, décodage, résultats, conclusion.

Chaque section est une scène Manim indépendante, rendue puis assemblée :
    manim render -r 1920,1080 --fps 30 --media_dir video/manim_media \\
          video/video_huffman.py IntroScene -o clip_intro.mp4
    ... (PrincipeScene, ArbreScene, EncodageScene, DecodageScene,
         ResultatsScene, ConclusionScene)
    ffmpeg -f concat -safe 0 -i liste.txt -c copy -an video/VIDEO_Huffman_HADDOU_MALAL.mp4
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from manim import *

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

import huffman  # noqa: E402

DOSSIER_VIDEO = Path(__file__).resolve().parent
MANIFEST = json.loads((DOSSIER_VIDEO / "minutage.json").read_text(encoding="utf-8"))
SECTIONS = {section["id"]: section for section in MANIFEST["sections"]}
FIN_VIDEO = MANIFEST["sections"][-1]["fin_s"]

# ---------------------------------------------------------------------------
# Palette et polices
# ---------------------------------------------------------------------------
FOND = "#0B1220"
CARTE = "#111C33"
CARTE_BORD = "#2B3F63"
BLEU = "#4EA1FF"
BLEU_CLAIR = "#9CC9FF"
VERT = "#4CD97B"
VERT_FONCE = "#123524"
JAUNE = "#FFD166"
ROUGE = "#FF6B6B"
BLANC = "#F4F7FB"
GRIS = "#9FB0C8"
GRIS_FONCE = "#5B6B82"

FONT = "Segoe UI"
FONT_GRAS = "Segoe UI"
FONT_CODE = "Consolas"


class BaseHuffman(Scene):
    """Socle commun aux 7 scènes (une scène par section de narration).

    `decalage` correspond au début absolu de la section dans la narration :
    il permet de réutiliser les mêmes temps absolus que le manifeste audio,
    alors que chaque scène Manim démarre à t = 0.
    """

    decalage: float = 0.0

    # ------------------------------------------------------------------ outils
    def attendre(self, temps_absolu: float) -> None:
        cible = temps_absolu - self.decalage
        reste = cible - self.time
        if reste > 0.02:
            self.wait(reste)
        elif reste < -0.08:
            print(f"[SYNCHRO] Dépassement de {-reste:.2f}s avant {cible:.2f}s")

    def fin_section(self, identifiant: str) -> None:
        self.attendre(SECTIONS[identifiant]["fin_s"])

    def transition(self, duree: float = 0.3) -> None:
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=duree)

    def carte(self, largeur: float, hauteur: float, fond: str = CARTE,
              bord: str = CARTE_BORD, epaisseur: float = 1.6) -> RoundedRectangle:
        return RoundedRectangle(
            width=largeur, height=hauteur, corner_radius=0.16,
            fill_color=fond, fill_opacity=1.0,
            stroke_color=bord, stroke_width=epaisseur,
        )

    def entete(self, texte: str, intervenant: str, couleur: str = BLEU) -> VGroup:
        barre = Rectangle(width=0.09, height=0.58, fill_color=couleur,
                          fill_opacity=1.0, stroke_width=0)
        barre.move_to([-6.72, 3.5, 0])
        titre = Text(texte, font=FONT, font_size=33, weight=BOLD, color=BLANC)
        titre.next_to(barre, RIGHT, buff=0.22)
        titre.align_to(barre, UP)
        if titre.width > 10.2:
            titre.scale_to_fit_width(10.2)
        nom = Text(intervenant, font=FONT, font_size=14, color=GRIS)
        nom.to_corner(UR, buff=0.42)
        return VGroup(barre, titre, nom)

    def ligne(self, texte: str, taille: float, couleur: str = BLANC,
              police: str = FONT, gras: bool = False, largeur_max: float | None = None) -> Text:
        t = Text(texte, font=police, font_size=taille, color=couleur,
                 weight=BOLD if gras else NORMAL)
        if largeur_max is not None and t.width > largeur_max:
            t.scale_to_fit_width(largeur_max)
        return t

    # ------------------------------------------------------------------ 1. INTRO
    def scene_intro(self) -> None:
        debut = SECTIONS["intro"]["debut_s"]

        petit = self.ligne("PROJET DE FIN DE MODULE  •  STRUCTURES DE DONNÉES",
                           18, BLEU_CLAIR, gras=True)
        petit.move_to([0, 3.05, 0])

        titre = Text("Codage de Huffman", font=FONT, font_size=72, weight=BOLD, color=BLANC)
        # Dégradé bleu -> vert appliqué aux lettres.
        for i, lettre in enumerate(titre):
            couleur = interpolate_color(ManimColor(BLEU), ManimColor(VERT), i / max(1, len(titre) - 1))
            lettre.set_color(couleur)
        titre.move_to([0, 1.65, 0])

        sous_titre = self.ligne("Compression de données sans perte en Python", 30, GRIS)
        sous_titre.next_to(titre, DOWN, buff=0.35)

        ligne_deco = Line(LEFT * 3.2, RIGHT * 3.2, color=BLEU, stroke_width=3)
        ligne_deco.next_to(sous_titre, DOWN, buff=0.45)

        # Cartes des deux présentateurs.
        def carte_presentateur(nom: str, role: str, couleur: str, x: float) -> VGroup:
            fond = self.carte(5.7, 1.55, CARTE, couleur, 2.0).move_to([x, -1.35, 0])
            barre = Rectangle(width=0.08, height=1.15, fill_color=couleur,
                              fill_opacity=1, stroke_width=0).move_to([x - 2.65, -1.35, 0])
            t_nom = self.ligne(nom, 27, BLANC, gras=True).move_to([x, -1.13, 0])
            t_role = self.ligne(role, 17, GRIS).move_to([x, -1.62, 0])
            return VGroup(fond, barre, t_nom, t_role)

        carte1 = carte_presentateur("HADDOU Outalha", "Principe et construction de l'arbre", BLEU, -3.05)
        carte2 = carte_presentateur("MALAL Yassine", "Encodage, décodage et résultats", VERT, 3.05)

        pied = self.ligne("ENSET Mohammedia  •  Filière GLSID 2 / IIBDCC 2 / CCN 2  •  Prof. RETAL Sara",
                          16, GRIS).move_to([0, -3.45, 0])

        self.play(FadeIn(petit, shift=DOWN * 0.2), run_time=0.6)
        self.play(Write(titre), run_time=1.2)
        self.play(FadeIn(sous_titre, shift=UP * 0.15), Create(ligne_deco), run_time=0.8)
        self.play(FadeIn(carte1, shift=RIGHT * 0.3), FadeIn(carte2, shift=LEFT * 0.3), run_time=0.9)
        self.play(FadeIn(pied), run_time=0.5)
        self.fin_section("intro")

    # ------------------------------------------------------------------ 2. PRINCIPE
    def scene_principe(self) -> None:
        section = SECTIONS["principe"]
        self.transition()
        entete = self.entete("Le principe du codage de Huffman", "HADDOU Outalha")
        self.play(FadeIn(entete, shift=DOWN * 0.15), run_time=0.5)

        # --- Panneau gauche : codage à longueur fixe (8 bits).
        gauche = self.carte(6.15, 2.75).move_to([-3.45, 1.45, 0])
        titre_g = self.ligne("Codage à longueur fixe (ASCII)", 21, GRIS, gras=True)
        titre_g.move_to([-3.45, 2.35, 0])
        bits_fixes = VGroup()
        for i in range(8):
            case = self.carte(0.5, 0.62, "#16243D", GRIS_FONCE, 1.2).move_to([-5.55 + i * 0.6, 1.55, 0])
            bit = self.ligne("0" if i % 2 == 0 else "1", 22, GRIS, police=FONT_CODE, gras=True).move_to(case)
            bits_fixes.add(VGroup(case, bit))
        legende_g = self.ligne("8 bits pour chaque caractère, même le plus fréquent",
                               16.5, GRIS).move_to([-3.45, 0.85, 0])
        groupe_gauche = VGroup(gauche, titre_g, bits_fixes, legende_g)
        self.play(FadeIn(groupe_gauche, shift=UP * 0.2), run_time=0.9)

        # --- Panneau droit : principe de Huffman.
        droite = self.carte(6.15, 2.75).move_to([3.45, 1.45, 0])
        titre_d = self.ligne("Codage de Huffman", 21, VERT, gras=True)
        titre_d.move_to([3.45, 2.35, 0])
        regle1 = self.ligne("Caractère fréquent  →  code COURT", 19, VERT, gras=True)
        regle1.move_to([3.45, 1.78, 0])
        regle2 = self.ligne("Caractère rare  →  code LONG", 19, JAUNE, gras=True)
        regle2.move_to([3.45, 1.28, 0])
        note_d = self.ligne("Codes préfixes : le décodage est unique", 16.5, GRIS)
        note_d.move_to([3.45, 0.78, 0])
        groupe_droit = VGroup(droite, titre_d, regle1, regle2, note_d)
        self.play(FadeIn(groupe_droit, shift=UP * 0.2), run_time=0.9)

        # --- Exemple fréquent : e (9 occurrences) -> 10 (2 bits).
        position_exemple = 10.0  # secondes après le début de la section
        self.attendre(section["debut_s"] + position_exemple)
        carte_e = self.carte(6.15, 1.75, "#0F2A22", VERT, 2.0).move_to([-3.45, -1.75, 0])
        e_char = Text("e", font=FONT_CODE, font_size=42, weight=BOLD, color=VERT)
        e_char.move_to([-5.75, -1.65, 0])
        e_info = self.ligne("9 occurrences  →  code 10", 23, BLANC, gras=True)
        e_info.move_to([-2.55, -1.45, 0])
        e_bits = self.ligne("seulement 2 bits", 21, VERT, gras=True)
        e_bits.move_to([-2.75, -1.95, 0])
        # Barre courte (2 bits).
        barre_e = VGroup(*[Rectangle(width=0.45, height=0.28, fill_color=VERT, fill_opacity=1,
                                     stroke_width=0).move_to([-5.1 + j * 0.5, -2.32, 0])
                           for j in range(2)])
        groupe_e = VGroup(carte_e, e_char, e_info, e_bits, barre_e)
        self.play(FadeIn(groupe_e, shift=UP * 0.25), run_time=0.9)

        # --- Exemple rare : c (1 occurrence) -> 01010 (5 bits).
        self.attendre(section["debut_s"] + 15.4)
        carte_c = self.carte(6.15, 1.75, "#2A2412", JAUNE, 2.0).move_to([3.45, -1.75, 0])
        c_char = Text("c", font=FONT_CODE, font_size=42, weight=BOLD, color=JAUNE)
        c_char.move_to([1.12, -1.65, 0])
        c_info = self.ligne("1 occurrence  →  code 01010", 20, BLANC, gras=True, largeur_max=4.05)
        c_info.move_to([4.12, -1.45, 0])
        c_bits = self.ligne("5 bits", 21, JAUNE, gras=True)
        c_bits.move_to([4.12, -1.95, 0])
        barre_c = VGroup(*[Rectangle(width=0.45, height=0.28, fill_color=JAUNE, fill_opacity=1,
                                     stroke_width=0).move_to([0.68 + j * 0.5, -2.32, 0])
                           for j in range(5)])
        groupe_c = VGroup(carte_c, c_char, c_info, c_bits, barre_c)
        self.play(FadeIn(groupe_c, shift=UP * 0.25), run_time=0.9)

        # --- Bandeau : compression sans perte.
        self.attendre(section["debut_s"] + 17.7)
        bandeau = self.carte(13.0, 0.55, "#12233B", BLEU, 1.4).move_to([0, -3.35, 0])
        texte_bandeau = self.ligne(
            "Compression sans perte : le texte décodé est strictement identique au texte original",
            18, BLEU_CLAIR, gras=True,
        ).move_to(bandeau)
        self.play(FadeIn(VGroup(bandeau, texte_bandeau), shift=UP * 0.15), run_time=0.6)
        self.fin_section("principe")

    # ------------------------------------------------------------------ 3. ARBRE
    def scene_arbre(self) -> None:
        section = SECTIONS["arbre"]
        self.transition()
        entete = self.entete("Construire l'arbre avec un tas min", "HADDOU Outalha")
        self.play(FadeIn(entete, shift=DOWN * 0.15), run_time=0.5)

        # Quatre étapes affichées en haut.
        etapes = [
            "1. Compter les\nfréquences",
            "2. Tas min\n(heapq)",
            "3. Fusionner les\n2 poids faibles",
            "4. Lire : 0 = gauche\n1 = droite",
        ]
        puces = VGroup()
        for i, texte_etape in enumerate(etapes):
            x = -4.95 + i * 3.3
            fond = self.carte(3.05, 0.72, CARTE, CARTE_BORD, 1.4).move_to([x, 2.66, 0])
            txt = Text(texte_etape, font=FONT, font_size=15.5, color=BLANC,
                       weight=BOLD, line_spacing=0.85).move_to(fond)
            if i == 2:
                txt.set_color(JAUNE)
            puces.add(VGroup(fond, txt))
        self.play(LaggedStart(*[FadeIn(p, shift=DOWN * 0.12) for p in puces],
                              lag_ratio=0.22), run_time=2.0)

        # Construction de l'arbre (mêmes données que le rapport).
        texte = "je veux et j'exige d'exquises excuses"
        frequences = huffman.analyser_frequences(texte)
        arbre = huffman.construire_arbre(frequences)

        positions: dict[int, tuple[int, int]] = {}
        feuilles = []

        def placer(noeud, profondeur: int) -> int:
            if noeud.est_feuille:
                x = len(feuilles)
                feuilles.append(noeud)
                positions[id(noeud)] = (x, profondeur)
                return x
            xg = placer(noeud.gauche, profondeur + 1)
            xd = placer(noeud.droite, profondeur + 1)
            x = (xg + xd) / 2
            positions[id(noeud)] = (x, profondeur)
            return x

        placer(arbre, 0)
        nb_feuilles = len(feuilles)

        def coord(x_arbre: int, profondeur: int) -> np.ndarray:
            sx = -6.35 + x_arbre * (12.7 / (nb_feuilles - 1))
            sy = 1.68 - profondeur * 0.87
            return np.array([sx, sy, 0.0])

        aretes: list[Line] = []
        etiquettes_bits: list[Text] = []
        noeuds: list[VGroup] = []
        feuilles_objets: list[VGroup] = []

        def parcourir(noeud) -> None:
            p = coord(*positions[id(noeud)])
            if not noeud.est_feuille:
                for enfant, bit, couleur in ((noeud.gauche, "0", BLEU), (noeud.droite, "1", ROUGE)):
                    q = coord(*positions[id(enfant)])
                    aretes.append(Line(p, q, color=GRIS_FONCE, stroke_width=2.1))
                    etiq = Text(bit, font=FONT_CODE, font_size=14, weight=BOLD, color=couleur)
                    etiq.move_to((p + q) / 2)
                    etiq.add_background_rectangle(color=FOND, opacity=0.9, buff=0.025)
                    etiquettes_bits.append(etiq)
                parcourir(noeud.gauche)
                parcourir(noeud.droite)

                cercle = Circle(radius=0.155, fill_color="#13233F", fill_opacity=1,
                                stroke_color=BLEU, stroke_width=1.7).move_to(p)
                poids = Text(str(noeud.frequence), font=FONT, font_size=12.5,
                             weight=BOLD, color=BLANC).move_to(p)
                noeuds.append(VGroup(cercle, poids))
            else:
                nom = "esp" if noeud.caractere == " " else noeud.caractere
                txt = Text(nom, font=FONT_CODE, font_size=13.5, weight=BOLD, color="#C9F7D6")
                boite = RoundedRectangle(
                    width=max(0.42, txt.width + 0.18), height=0.33, corner_radius=0.07,
                    fill_color=VERT_FONCE, fill_opacity=1, stroke_color=VERT, stroke_width=1.5,
                ).move_to(p)
                txt.move_to(p)
                feuilles_objets.append(VGroup(boite, txt))

        parcourir(arbre)

        # Les arêtes se dessinent, puis les nœuds et les feuilles apparaissent.
        self.attendre(section["debut_s"] + 5.6)
        self.play(LaggedStart(*[Create(a) for a in aretes], lag_ratio=0.055), run_time=3.2)
        self.play(LaggedStart(*[FadeIn(n, scale=0.8) for n in noeuds], lag_ratio=0.05),
                  LaggedStart(*[FadeIn(f, scale=0.8) for f in feuilles_objets], lag_ratio=0.04),
                  run_time=0.9)

        # Les 0 et 1 apparaissent quand la voix explique la lecture des codes.
        self.attendre(section["debut_s"] + 12.9)
        self.play(LaggedStart(*[FadeIn(e, scale=0.7) for e in etiquettes_bits], lag_ratio=0.045),
                  run_time=1.1)

        legende = self.ligne(
            "Chaque feuille = un caractère  •  le chemin racine → feuille donne son code",
            17, GRIS,
        ).move_to([0, -3.5, 0])
        self.play(FadeIn(legende), run_time=0.5)
        self.fin_section("arbre")

    # ------------------------------------------------------------------ 4. ENCODAGE
    def scene_encodage(self) -> None:
        section = SECTIONS["encodage"]
        self.transition()
        entete = self.entete("Table des codes et encodage", "MALAL Yassine", VERT)
        self.play(FadeIn(entete, shift=DOWN * 0.15), run_time=0.5)

        # --- Table des codes (extrait) à gauche.
        panneau = self.carte(5.55, 5.6).move_to([-3.62, -0.35, 0])
        titre_table = self.ligne("Table des codes (extrait)", 21, BLANC, gras=True)
        titre_table.move_to([-3.62, 2.1, 0])

        colonnes_x = [-6.02, -4.55, -3.35, -2.05]
        entetes = ["Caract.", "Fréq.", "Code", "Bits"]
        ligne_entete = VGroup()
        for x, texte_h in zip(colonnes_x, entetes):
            t = self.ligne(texte_h, 15, GRIS, gras=True).move_to([x, 1.63, 0])
            ligne_entete.add(t)
        filet = Line([-6.25, 1.42, 0], [-1.0, 1.42, 0], color=CARTE_BORD, stroke_width=1.5)

        donnees = [
            ("e", "9", "10", "2"),
            ("espace", "5", "110", "3"),
            ("s", "4", "1111", "4"),
            ("x", "4", "000", "3"),
            ("u", "3", "1110", "4"),
            ("'", "2", "0010", "4"),
            ("i", "2", "0011", "4"),
            ("j", "2", "0100", "4"),
            ("c", "1", "01010", "5"),
        ]
        lignes = VGroup()
        for idx, (car, freq, code, bits) in enumerate(donnees):
            y = 1.08 - idx * 0.40
            couleur = BLANC
            couleur_code = BLEU_CLAIR
            if car == "e":
                couleur, couleur_code = VERT, VERT
            elif car == "c":
                couleur, couleur_code = JAUNE, JAUNE
            elif car == "x":
                couleur_code = JAUNE
            t_car = self.ligne(car, 16.5, couleur, gras=(car in ("e", "c"))).move_to([colonnes_x[0], y, 0])
            t_freq = self.ligne(freq, 16.5, couleur, police=FONT_CODE,
                                gras=(car in ("e", "c"))).move_to([colonnes_x[1], y, 0])
            t_code = self.ligne(code, 17, couleur_code, police=FONT_CODE,
                                gras=True).move_to([colonnes_x[2], y, 0])
            t_bits = self.ligne(bits, 16.5, couleur, police=FONT_CODE,
                                gras=(car in ("e", "c"))).move_to([colonnes_x[3], y, 0])
            lignes.add(VGroup(t_car, t_freq, t_code, t_bits))

        self.play(FadeIn(panneau, shift=UP * 0.15), FadeIn(titre_table), FadeIn(ligne_entete),
                  Create(filet), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.12) for l in lignes],
                              lag_ratio=0.10), run_time=2.3)

        # --- Correspondance caractère -> code (à droite, en haut).
        panneau_haut = self.carte(6.35, 2.35).move_to([3.72, 1.25, 0])
        titre_correspondance = self.ligne(
            "Remplacer chaque caractère par son code", 18.5, GRIS, gras=True
        ).move_to([3.72, 2.05, 0])

        def ligne_correspondance(car: str, code: str, couleur: str, y: float) -> VGroup:
            t_car = self.ligne(car, 30, BLANC, police=FONT_CODE, gras=True)
            t_fleche = self.ligne("→", 26, GRIS)
            t_code = self.ligne(code, 30, couleur, police=FONT_CODE, gras=True)
            groupe = VGroup(t_car, t_fleche, t_code).arrange(RIGHT, buff=0.35)
            groupe.move_to([3.72, y, 0])
            return groupe

        ligne_e = ligne_correspondance("e", "10", VERT, 1.50)
        ligne_esp = ligne_correspondance("espace", "110", BLEU, 0.95)
        ligne_x = ligne_correspondance("x", "000", JAUNE, 0.40)

        self.play(FadeIn(VGroup(panneau_haut, titre_correspondance), shift=UP * 0.1), run_time=0.6)
        self.attendre(section["debut_s"] + 6.4)
        self.play(FadeIn(ligne_e, shift=RIGHT * 0.2), run_time=0.7)
        self.attendre(section["debut_s"] + 8.3)
        self.play(FadeIn(ligne_esp, shift=RIGHT * 0.2), run_time=0.7)
        self.attendre(section["debut_s"] + 10.2)
        self.play(FadeIn(ligne_x, shift=RIGHT * 0.2), run_time=0.7)

        # --- Flux binaire complet (127 bits) et bilan.
        panneau_bas = self.carte(6.35, 2.5).move_to([3.72, -1.6, 0])
        titre_flux = self.ligne("Flux binaire obtenu : 127 bits", 18.5, GRIS, gras=True)
        titre_flux.move_to([3.72, -0.62, 0])

        texte = "je veux et j'exige d'exquises excuses"
        freq = huffman.analyser_frequences(texte)
        arbre = huffman.construire_arbre(freq)
        codes = huffman.generer_codes(arbre)
        bits = huffman.encoder(texte, codes)
        lignes_bits = [bits[i:i + 44] for i in range(0, len(bits), 44)]
        mobjets_bits = VGroup()
        for i, ligne_bits in enumerate(lignes_bits):
            t = self.ligne(ligne_bits, 13.5, "#BFD7FF", police=FONT_CODE)
            if t.width > 5.85:
                t.scale_to_fit_width(5.85)
            t.move_to([3.72, -1.08 - i * 0.36, 0])
            mobjets_bits.add(t)

        bilan = self.ligne("37 caractères  →  127 bits  =  16 octets", 19, VERT, gras=True)
        bilan.move_to([3.72, -2.42, 0])
        if bilan.width > 5.9:
            bilan.scale_to_fit_width(5.9)

        self.attendre(section["debut_s"] + 13.2)
        self.play(FadeIn(panneau_bas, shift=UP * 0.15), FadeIn(titre_flux), run_time=0.6)
        self.play(Write(mobjets_bits), run_time=1.3)
        self.attendre(section["debut_s"] + 16.6)
        self.play(FadeIn(bilan, scale=1.05), run_time=0.6)

        # Bandeau de gain théorique.
        self.attendre(section["debut_s"] + 17.8)
        bandeau = self.carte(13.0, 0.5, "#12233B", BLEU, 1.4).move_to([0, -3.48, 0])
        texte_bandeau = self.ligne(
            "Flux seul : 16 octets au lieu de 37 octets  →  gain théorique de 56,8 %",
            18, BLEU_CLAIR, gras=True,
        ).move_to(bandeau)
        self.play(FadeIn(VGroup(bandeau, texte_bandeau), shift=UP * 0.15), run_time=0.5)
        self.fin_section("encodage")

    # ------------------------------------------------------------------ 5. DÉCODAGE
    def scene_decodage(self) -> None:
        section = SECTIONS["decodage"]
        self.transition()
        entete = self.entete("Encoder et décoder en ligne de commande", "MALAL Yassine", VERT)
        self.play(FadeIn(entete, shift=DOWN * 0.15), run_time=0.5)

        # --- Fenêtre de terminal (gauche).
        terminal = self.carte(7.45, 4.65, "#0D1729", "#31476B", 1.8).move_to([-3.32, -0.45, 0])
        barre_term = RoundedRectangle(width=7.45, height=0.42, corner_radius=0.16,
                                      fill_color="#1B2A44", fill_opacity=1, stroke_width=0)
        barre_term.move_to([-3.32, 2.085, 0])
        # Masquer les coins inférieurs de la barre avec un rectangle.
        bas_barre = Rectangle(width=7.35, height=0.24, fill_color="#1B2A44",
                              fill_opacity=1, stroke_width=0).move_to([-3.32, 1.94, 0])
        pastilles = VGroup(
            *[Circle(radius=0.065, fill_color=c, fill_opacity=1, stroke_width=0).move_to([-6.7 + j * 0.22, 2.085, 0])
              for j, c in enumerate([ROUGE, JAUNE, VERT])]
        )
        titre_term = self.ligne("Terminal — projet_structure_donnee", 14, GRIS)
        titre_term.move_to([-3.0, 2.085, 0])

        lignes_terminal = [
            ("$ python huffman.py encoder exemples/exemple.txt", VERT),
            ("Fichier compressé : resultats/exemple.huff", BLANC),
            ("Décodage de vérification : OK (texte identique)", VERT),
            ("", BLANC),
            ("$ python huffman.py decoder resultats/exemple.huff", VERT),
            ("Texte décodé : je veux et j'exige d'exquises excuses", BLANC),
        ]
        objets_lignes = []
        for i, (contenu, couleur) in enumerate(lignes_terminal):
            if not contenu:
                objets_lignes.append(None)
                continue
            t = self.ligne(contenu, 15, couleur, police=FONT_CODE, largeur_max=6.95)
            t.move_to([-6.72 + t.width / 2, 1.62 - i * 0.56, 0])
            objets_lignes.append(t)

        self.play(FadeIn(VGroup(terminal, barre_term, bas_barre, pastilles, titre_term),
                         shift=UP * 0.15), run_time=0.7)

        # Ligne 1 à 3 quand la voix parle de la commande encoder.
        self.attendre(section["debut_s"] + 2.2)
        self.play(Write(objets_lignes[0]), run_time=0.7)
        self.attendre(section["debut_s"] + 5.0)
        self.play(FadeIn(objets_lignes[1], shift=RIGHT * 0.1), run_time=0.5)
        self.play(FadeIn(objets_lignes[2], shift=RIGHT * 0.1), run_time=0.5)

        # --- Panneau format .huff (droite, haut).
        panneau_format = self.carte(6.15, 3.05).move_to([3.7, 1.22, 0])
        titre_format = self.ligne("Contenu du fichier .huff", 21, BLANC, gras=True)
        titre_format.move_to([3.7, 2.35, 0])
        blocs = [
            ("HUFF1", "en-tête / numéro de format", BLEU),
            ("Arbre JSON", "permet de reconstruire l'arbre", VERT),
            ("Nombre de bits", "ignore les zéros de bourrage", JAUNE),
            ("Octets compressés", "le flux binaire regroupé par 8", BLEU_CLAIR),
        ]
        objets_blocs = VGroup()
        for i, (gauche_txt, droite_txt, couleur) in enumerate(blocs):
            y = 1.78 - i * 0.48
            # Deux colonnes fixes : valeur à gauche, explication à droite.
            t1 = self.ligne(gauche_txt, 15, couleur, police=FONT_CODE, gras=True, largeur_max=2.25)
            t1.move_to([0.95 + t1.width / 2, y, 0])
            t2 = self.ligne(droite_txt, 13.5, GRIS, largeur_max=2.85)
            t2.move_to([3.15 + t2.width / 2, y, 0])
            objets_blocs.add(VGroup(t1, t2))
        self.play(FadeIn(panneau_format, shift=UP * 0.15), FadeIn(titre_format), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.12) for b in objets_blocs],
                              lag_ratio=0.15), run_time=1.8)

        # --- Lignes 4 et 5 du terminal (commande decoder).
        self.attendre(section["debut_s"] + 8.8)
        self.play(Write(objets_lignes[4]), run_time=0.7)
        self.play(FadeIn(objets_lignes[5], shift=RIGHT * 0.1), run_time=0.5)

        # --- Panneau "Compression sans perte" (droite, bas).
        panneau_sans_perte = self.carte(6.15, 2.25, "#0F2A22", VERT, 2.0).move_to([3.7, -1.72, 0])
        rond = Circle(radius=0.28, fill_color=VERT, fill_opacity=1, stroke_width=0)
        rond.move_to([1.15, -1.45, 0])
        coche = Text("✓", font="Segoe UI Symbol", font_size=30, weight=BOLD, color=FOND)
        coche.move_to(rond)
        t_perte = self.ligne("Compression sans perte", 23, VERT, gras=True)
        t_perte.move_to([3.9, -1.45, 0])
        t_egal = self.ligne("Texte décodé  =  texte original", 19, BLANC, gras=True)
        t_egal.move_to([3.7, -1.98, 0])
        t_taille = self.ligne("exemple.huff : 111 octets (en-tête inclus)", 15.5, GRIS)
        t_taille.move_to([3.7, -2.45, 0])
        groupe_perte = VGroup(panneau_sans_perte, rond, coche, t_perte, t_egal, t_taille)
        self.attendre(section["debut_s"] + 11.0)
        self.play(FadeIn(groupe_perte, scale=1.03), run_time=0.7)
        self.fin_section("decodage")

    # ------------------------------------------------------------------ 6. RÉSULTATS
    def scene_resultats(self) -> None:
        section = SECTIONS["resultats"]
        self.transition()
        entete = self.entete("Taux de compression obtenus", "MALAL Yassine", VERT)
        self.play(FadeIn(entete, shift=DOWN * 0.15), run_time=0.5)

        # Formule en haut.
        formule = self.carte(13.0, 0.6, CARTE, CARTE_BORD, 1.4).move_to([0, 2.78, 0])
        t_formule = self.ligne(
            "Taux = taille compressée / taille originale        •        Gain = 1 − Taux",
            19, BLEU_CLAIR, gras=True,
        ).move_to(formule)
        self.play(FadeIn(VGroup(formule, t_formule), shift=UP * 0.1), run_time=0.6)

        # --- Tableau des trois fichiers (gauche).
        panneau_table = self.carte(6.85, 4.55).move_to([-3.55, -0.52, 0])  # x: -6.975..-0.125, y: 1.755..-2.795
        xs = [-6.78, -4.55, -3.58, -2.60, -1.55, -0.62]
        entetes = [("Fichier", False), ("Original", False), ("Flux", False), (".huff", False),
                   ("Gain\nflux", True), ("Gain\nfichier", True)]
        ligne_h = VGroup()
        for x, (texte_h, sur_deux_lignes) in zip(xs, entetes):
            if sur_deux_lignes:
                t = Text(texte_h, font=FONT, font_size=14, color=GRIS,
                         weight=BOLD, line_spacing=0.8)
            else:
                t = self.ligne(texte_h, 14, GRIS, gras=True)
            if texte_h == "Fichier":
                t.move_to([x + t.width / 2, 1.26, 0])
            else:
                t.move_to([x, 1.26, 0])
            ligne_h.add(t)
        filet_h = Line([-6.82, 0.95, 0], [-0.28, 0.95, 0], color=CARTE_BORD, stroke_width=1.4)

        donnees = [
            ("exemple.txt", "37 o", "16 o", "111 o", "56,8 %", "−200,0 %"),
            ("texte_long.txt", "1 513 o", "802 o", "1 144 o", "47,0 %", "24,4 %"),
            ("texte_repete.txt", "995 o", "455 o", "569 o", "54,3 %", "42,8 %"),
        ]
        lignes_table = VGroup()
        for idx, ligne in enumerate(donnees):
            y = 0.57 - idx * 0.64
            objets = VGroup()
            for j, valeur in enumerate(ligne):
                couleur = BLANC
                if j >= 4:
                    couleur = VERT if not valeur.startswith("−") else ROUGE
                if idx == 1:
                    couleur = VERT if j in (4, 5) else BLANC
                police = FONT_CODE if 1 <= j <= 3 else FONT
                taille = 15 if j == 0 else 15.5
                t = self.ligne(valeur, taille, couleur, police=police,
                               gras=(j == 0 or j >= 4), largeur_max=1.35 if j == 0 else 0.92)
                if j == 0:
                    t.move_to([xs[0] + t.width / 2, y, 0])
                else:
                    t.move_to([xs[j], y, 0])
                objets.add(t)
            lignes_table.add(VGroup(*objets))

        note_table = self.ligne(
            "Taux et gain mesurés sur les fichiers réels (octets)  •  .huff = en-tête inclus",
            13.5, GRIS,
        ).move_to([-3.55, -2.32, 0])
        if note_table.width > 6.4:
            note_table.scale_to_fit_width(6.4)

        self.play(FadeIn(panneau_table, shift=UP * 0.15), FadeIn(ligne_h), Create(filet_h), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.12) for l in lignes_table],
                              lag_ratio=0.22), run_time=1.8)
        self.play(FadeIn(note_table), run_time=0.4)

        # Surlignage de la ligne texte_long.txt.
        self.attendre(section["debut_s"] + 5.2)
        surbrillance = RoundedRectangle(
            width=6.45, height=0.52, corner_radius=0.08,
            fill_color="#123524", fill_opacity=0.55, stroke_color=VERT, stroke_width=1.4,
        ).move_to([-3.55, -0.07, 0])
        self.play(FadeIn(surbrillance), run_time=0.5)
        self.bring_to_front(lignes_table)

        # --- Graphique en barres (droite) pour le texte long.
        panneau_graph = self.carte(6.0, 4.55).move_to([3.7, -0.52, 0])  # x: 0.7..6.7
        titre_graph = self.ligne("Texte long — 1 477 caractères", 20, BLANC, gras=True)
        titre_graph.move_to([3.7, 1.25, 0])

        x0 = 1.0
        echelle = 4.25 / 1513.0
        barres_def = [
            ("Original : 1 513 octets", 1513, GRIS, "1 513 o", 0.60),
            ("Flux binaire : 802 octets", 802, BLEU, "802 o   (−47 %)", -0.42),
            ("Fichier .huff : 1 144 octets", 1144, VERT, "1 144 o   (−24 %)", -1.44),
        ]
        objets_barres = []
        for etiquette, valeur, couleur, valeur_txt, y in barres_def:
            t_lab = self.ligne(etiquette, 15.5, BLANC, gras=True)
            t_lab.move_to([x0 + t_lab.width / 2, y + 0.28, 0])
            barre = Rectangle(width=valeur * echelle, height=0.30, fill_color=couleur,
                              fill_opacity=1, stroke_width=0).move_to([x0, y, 0])
            barre.align_to([x0, y, 0], LEFT)
            t_val = self.ligne(valeur_txt, 15, couleur, police=FONT_CODE, gras=True)
            t_val.next_to(barre, RIGHT, buff=0.12).align_to(barre, UP).shift(DOWN * 0.07)
            if t_val.get_right()[0] > 6.55:
                t_val.scale_to_fit_width(max(0.5, 6.55 - t_val.get_left()[0]))
            objets_barres.append((t_lab, barre, t_val))

        self.play(FadeIn(VGroup(panneau_graph, titre_graph), shift=UP * 0.15), run_time=0.6)
        for idx, (t_lab, barre, t_val) in enumerate(objets_barres):
            self.attendre(section["debut_s"] + 7.2 + idx * 1.25)
            self.play(FadeIn(t_lab, shift=RIGHT * 0.15), GrowFromEdge(barre, LEFT),
                      FadeIn(t_val), run_time=0.9)

        note_graph = self.ligne(
            "Gain sur le flux : 47,0 %   •   gain fichier complet : 24,4 %",
            15, VERT, gras=True,
        ).move_to([3.7, -2.28, 0])
        if note_graph.width > 5.6:
            note_graph.scale_to_fit_width(5.6)
        self.attendre(section["debut_s"] + 11.8)
        self.play(FadeIn(note_graph), run_time=0.5)

        # --- Bandeau de conclusion (bas).
        self.attendre(section["debut_s"] + 13.7)
        bandeau = self.carte(13.0, 0.5, "#12233B", BLEU, 1.4).move_to([0, -3.5, 0])
        texte_bandeau = self.ligne(
            "Même avec l'en-tête, le fichier complet reste 24 % plus petit que l'original",
            18, BLEU_CLAIR, gras=True,
        ).move_to(bandeau)
        self.play(FadeIn(VGroup(bandeau, texte_bandeau), shift=UP * 0.15), run_time=0.5)
        self.fin_section("resultats")

    # ------------------------------------------------------------------ 7. CONCLUSION
    def scene_conclusion(self) -> None:
        self.transition()
        titre = Text("Conclusion", font=FONT, font_size=52, weight=BOLD, color=BLANC)
        titre.move_to([0, 2.55, 0])
        souligne = Line(LEFT * 1.8, RIGHT * 1.8, color=BLEU, stroke_width=3.5)
        souligne.next_to(titre, DOWN, buff=0.18)

        etiquettes = [("✓  Simple", BLEU), ("✓  Rapide", JAUNE), ("✓  Sans perte", VERT)]
        chips = VGroup()
        for i, (texte_chip, couleur) in enumerate(etiquettes):
            x = -3.85 + i * 3.85
            fond = self.carte(3.25, 0.78, CARTE, couleur, 2.0).move_to([x, 1.35, 0])
            txt = self.ligne(texte_chip, 27, couleur, gras=True).move_to(fond)
            chips.add(VGroup(fond, txt))

        techno = self.ligne("Arbres binaires   •   Tas min (heapq)   •   Python",
                            24, GRIS).move_to([0, 0.28, 0])

        self.play(Write(titre), Create(souligne), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(c, scale=1.06) for c in chips], lag_ratio=0.18), run_time=1.2)
        self.play(FadeIn(techno, shift=UP * 0.12), run_time=0.6)

        # Remerciements synchronisés avec la fin de la voix.
        self.attendre(SECTIONS["conclusion"]["debut_s"] + 7.6)
        merci = Text("Merci de votre attention", font=FONT, font_size=46,
                     weight=BOLD, color=BLANC).move_to([0, -1.15, 0])
        self.play(FadeIn(merci, shift=UP * 0.2, scale=1.04), run_time=0.8)

        noms = self.ligne("HADDOU Outalha   &   MALAL Yassine", 25, BLEU_CLAIR, gras=True)
        noms.move_to([0, -2.22, 0])
        ecole = self.ligne("ENSET Mohammedia  —  Structures de Données  —  Prof. RETAL Sara",
                           16, GRIS).move_to([0, -2.75, 0])
        lien = self.ligne("github.com/haddou111/projet_structure_donnee", 15, BLEU,
                          police=FONT_CODE).move_to([0, -3.38, 0])
        self.play(FadeIn(VGroup(noms, ecole, lien), shift=UP * 0.1), run_time=0.6)
        self.fin_section("conclusion")


# ---------------------------------------------------------------------------
# Scènes séparées (pour un montage audio/vidéo section par section sans dérive)
# ---------------------------------------------------------------------------

class IntroScene(BaseHuffman):
    def construct(self) -> None:
        self.camera.background_color = FOND
        self.decalage = 0.0
        self.scene_intro()


class PrincipeScene(BaseHuffman):
    def construct(self) -> None:
        self.camera.background_color = FOND
        self.decalage = SECTIONS["intro"]["fin_s"]
        self.scene_principe()


class ArbreScene(BaseHuffman):
    def construct(self) -> None:
        self.camera.background_color = FOND
        self.decalage = SECTIONS["principe"]["fin_s"]
        self.scene_arbre()


class EncodageScene(BaseHuffman):
    def construct(self) -> None:
        self.camera.background_color = FOND
        self.decalage = SECTIONS["arbre"]["fin_s"]
        self.scene_encodage()


class DecodageScene(BaseHuffman):
    def construct(self) -> None:
        self.camera.background_color = FOND
        self.decalage = SECTIONS["encodage"]["fin_s"]
        self.scene_decodage()


class ResultatsScene(BaseHuffman):
    def construct(self) -> None:
        self.camera.background_color = FOND
        self.decalage = SECTIONS["decodage"]["fin_s"]
        self.scene_resultats()


class ConclusionScene(BaseHuffman):
    def construct(self) -> None:
        self.camera.background_color = FOND
        self.decalage = SECTIONS["resultats"]["fin_s"]
        self.scene_conclusion()
