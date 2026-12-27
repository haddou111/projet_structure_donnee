#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère les figures du rapport : arbre de Huffman, schéma du principe et graphique.

Usage : python tools/generer_images.py
"""

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)

import huffman  # noqa: E402

DOSSIER_IMAGES = os.path.join(RACINE, "rapport", "images")
DOSSIER_RESULTATS = os.path.join(RACINE, "resultats")


def etiquette_feuille(caractere: str, frequence: int, code: str) -> str:
    if caractere == " ":
        nom = "esp"
    elif caractere == "\n":
        nom = "\\n"
    else:
        nom = caractere
    return f"{nom}\n{frequence}\n{code}"


def dessiner_arbre(texte: str, chemin_image: str) -> None:
    frequences = huffman.analyser_frequences(texte)
    arbre = huffman.construire_arbre(frequences)
    codes = huffman.generer_codes(arbre)

    positions = {}
    noeuds_par_id = {}
    feuilles = []

    def placer(noeud, profondeur):
        noeuds_par_id[id(noeud)] = noeud
        if noeud.est_feuille:
            x = len(feuilles)
            feuilles.append((x, profondeur, noeud))
            positions[id(noeud)] = (x, profondeur)
            return x
        xg = placer(noeud.gauche, profondeur + 1)
        xd = placer(noeud.droite, profondeur + 1)
        x = (xg + xd) / 2
        positions[id(noeud)] = (x, profondeur)
        return x

    placer(arbre, 0)
    profondeur_max = max(p[1] for p in positions.values())
    nb_feuilles = len(feuilles)

    fig, ax = plt.subplots(figsize=(11.5, 7.3), dpi=260)
    ax.set_xlim(-0.7, nb_feuilles - 0.3)
    ax.set_ylim(profondeur_max + 0.7, -0.75)
    ax.axis("off")

    def dessiner_aretes(noeud):
        if noeud.est_feuille:
            return
        x, y = positions[id(noeud)]
        for enfant, bit, decalage in ((noeud.gauche, "0", -0.14), (noeud.droite, "1", 0.14)):
            xe, ye = positions[id(enfant)]
            ax.plot([x, xe], [y, ye], color="#607D8B", linewidth=1.5, zorder=1)
            xm, ym = (x + xe) / 2, (y + ye) / 2
            ax.text(
                xm + decalage, ym, bit, fontsize=11.5, fontweight="bold",
                color="#C62828" if bit == "1" else "#1565C0",
                ha="center", va="center", zorder=4,
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.9),
            )
            dessiner_aretes(enfant)

    dessiner_aretes(arbre)

    for noeud_id, (x, y) in positions.items():
        noeud = noeuds_par_id[noeud_id]
        if noeud.est_feuille:
            ax.text(
                x, y, etiquette_feuille(noeud.caractere, noeud.frequence, codes[noeud.caractere]),
                ha="center", va="center", fontsize=11.5, linespacing=1.05,
                bbox=dict(boxstyle="round,pad=0.36", facecolor="#E8F5E9", edgecolor="#2E7D32", linewidth=1.6),
                zorder=3,
            )
        else:
            ax.text(
                x, y, str(noeud.frequence),
                ha="center", va="center", fontsize=11.5, fontweight="bold", color="#0D47A1",
                bbox=dict(boxstyle="circle,pad=0.40", facecolor="#E3F2FD", edgecolor="#1565C0", linewidth=1.6),
                zorder=3,
            )

    ax.set_title(
        "Arbre de Huffman de l'exemple  (0 = gauche, 1 = droite)",
        fontsize=14.5, fontweight="bold", pad=6, color="#1A237E",
    )
    fig.tight_layout()
    fig.savefig(chemin_image, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def dessiner_schema(chemin_image: str) -> None:
    etapes = [
        ("1. Texte original", "fichier .txt\n(encodé en UTF-8)"),
        ("2. Analyse des\nfréquences", "dictionnaire\ncaractère → nombre"),
        ("3. Construction\nde l'arbre", "tas min (heapq)\nfusions successives"),
        ("4. Génération\ndes codes", "parcours de l'arbre\n0 à gauche, 1 à droite"),
        ("5. Encodage\nbinaire", "un code binaire\npar caractère"),
        ("6. Fichier .huff", "en-tête + arbre\n+ bits compressés"),
    ]
    couleurs = ["#E8F5E9", "#E3F2FD", "#FFF3E0", "#F3E5F5", "#E0F7FA", "#FCE4EC"]

    fig, ax = plt.subplots(figsize=(11, 4.9), dpi=240)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.9)
    ax.axis("off")

    largeur, hauteur = 3.0, 1.34
    xs = [0.5, 4.0, 7.5]
    y_haut, y_bas = 3.15, 0.95

    def dessiner_boite(i, x, y):
        titre, sous_titre = etapes[i]
        ax.add_patch(FancyBboxPatch(
            (x, y), largeur, hauteur, boxstyle="round,pad=0.05,rounding_size=0.14",
            linewidth=1.8, edgecolor="#37474F", facecolor=couleurs[i], zorder=2,
        ))
        ax.text(x + largeur / 2, y + hauteur - 0.43, titre, ha="center", va="center",
                fontsize=15, fontweight="bold", color="#1A237E", zorder=3, linespacing=1.05)
        ax.text(x + largeur / 2, y + 0.34, sous_titre, ha="center", va="center",
                fontsize=12.5, color="#37474F", zorder=3, linespacing=1.05)

    for i in range(3):
        dessiner_boite(i, xs[i], y_haut)
        dessiner_boite(i + 3, xs[i], y_bas)

    # Flèches horizontales des deux rangées.
    for y in (y_haut, y_bas):
        for x in xs[:-1]:
            ax.add_patch(FancyArrowPatch(
                (x + largeur + 0.06, y + hauteur / 2),
                (x + largeur + 0.43, y + hauteur / 2),
                arrowstyle="-|>", mutation_scale=18, linewidth=2.0, color="#455A64", zorder=1,
            ))

    # Liaison entre l'étape 3 et l'étape 4 (retour en début de seconde rangée).
    x_depart = xs[2] + largeur / 2
    y_milieu = (y_haut + y_bas + hauteur) / 2
    ax.plot([x_depart, x_depart], [y_haut, y_milieu], color="#455A64", linewidth=2.0, zorder=1)
    ax.plot([x_depart, xs[0] + largeur / 2], [y_milieu, y_milieu], color="#455A64", linewidth=2.0, zorder=1)
    ax.add_patch(FancyArrowPatch(
        (xs[0] + largeur / 2, y_milieu),
        (xs[0] + largeur / 2, y_bas + hauteur + 0.04),
        arrowstyle="-|>", mutation_scale=18, linewidth=2.0, color="#455A64", zorder=1,
    ))
    ax.text(5.5, y_milieu + 0.12, "On poursuit avec les étapes 4 à 6",
            ha="center", va="bottom", fontsize=11.5, style="italic", color="#455A64")

    # Bandeau décodage.
    ax.add_patch(FancyBboxPatch(
        (0.5, 0.12), 10.0, 0.55, boxstyle="round,pad=0.04,rounding_size=0.12",
        linewidth=1.5, edgecolor="#2E7D32", facecolor="#F1F8E9", zorder=2,
    ))
    ax.text(
        5.5, 0.395,
        "Décodage : lire les bits, descendre dans l'arbre (0 = gauche, 1 = droite) et revenir\n"
        "à la racine à chaque feuille  →  on retrouve exactement le texte original",
        ha="center", va="center", fontsize=12.5, color="#1B5E20", fontweight="bold",
        zorder=3, linespacing=1.05,
    )
    fig.tight_layout()
    fig.savefig(chemin_image, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def dessiner_graphique(chemin_image: str) -> None:
    with open(os.path.join(DOSSIER_RESULTATS, "statistiques.json"), encoding="utf-8") as fichier:
        stats = json.load(fichier)

    noms = ["Exemple\n(37 car.)", "Texte long\n(1477 car.)", "Texte répétitif\n(995 car.)"]
    gains_flux = [s["gain_flux"] * 100 for s in stats]
    gains_fichier = [s["gain_fichier"] * 100 for s in stats]

    fig, axes = plt.subplots(1, 2, figsize=(9.8, 4.3), dpi=250)

    def barres(ax, valeurs, titre, couleur, limites):
        couleurs = [couleur if v >= 0 else "#EF5350" for v in valeurs]
        rects = ax.bar(noms, valeurs, color=couleurs, edgecolor="#37474F", linewidth=0.9,
                       width=0.58, zorder=3)
        ax.axhline(0, color="#37474F", linewidth=1.0)
        ax.set_title(titre, fontsize=12.5, fontweight="bold", color="#1A237E", pad=8)
        ax.set_ylabel("Gain (%)", fontsize=10.5)
        ax.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
        ax.tick_params(axis="x", labelsize=10)
        ax.tick_params(axis="y", labelsize=9.5)
        ax.set_ylim(*limites)
        for rect, valeur in zip(rects, valeurs):
            y = rect.get_height()
            va = "bottom" if y >= 0 else "top"
            decalage = 1.8 if y >= 0 else -1.8
            ax.text(rect.get_x() + rect.get_width() / 2, y + decalage,
                    f"{valeur:+.1f} %", ha="center", va=va, fontsize=10.5, fontweight="bold")

    barres(axes[0], gains_flux, "Gain théorique du flux binaire seul", "#42A5F5", (-6, 78))
    barres(axes[1], gains_fichier, "Gain réel du fichier .huff complet", "#66BB6A", (-240, 78))

    fig.suptitle("Comparaison des gains de compression selon le fichier", fontsize=13.5,
                 fontweight="bold", color="#1A237E", y=1.01)
    fig.tight_layout()
    fig.savefig(chemin_image, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    os.makedirs(DOSSIER_IMAGES, exist_ok=True)
    with open(os.path.join(RACINE, "exemples", "exemple.txt"), encoding="utf-8") as fichier:
        texte_exemple = fichier.read()

    dessiner_arbre(texte_exemple, os.path.join(DOSSIER_IMAGES, "arbre_huffman.png"))
    dessiner_schema(os.path.join(DOSSIER_IMAGES, "schema_algorithme.png"))
    dessiner_graphique(os.path.join(DOSSIER_IMAGES, "comparaison_gains.png"))
    print("Images générées dans :", DOSSIER_IMAGES)


if __name__ == "__main__":
    main()
