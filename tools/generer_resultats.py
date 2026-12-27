#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère les fichiers compressés, les décodages et les statistiques du projet.

Usage : python tools/generer_resultats.py
"""

import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)

import huffman  # noqa: E402

EXEMPLES = ["exemple", "texte_long", "texte_repete"]


def main() -> None:
    dossier_exemples = os.path.join(RACINE, "exemples")
    dossier_resultats = os.path.join(RACINE, "resultats")
    os.makedirs(dossier_resultats, exist_ok=True)

    statistiques = []

    for nom in EXEMPLES:
        chemin_txt = os.path.join(dossier_exemples, nom + ".txt")
        with open(chemin_txt, "r", encoding="utf-8") as fichier:
            texte = fichier.read()

        frequences = huffman.analyser_frequences(texte)
        arbre = huffman.construire_arbre(frequences)
        codes = huffman.generer_codes(arbre)
        bits = huffman.encoder(texte, codes)

        chemin_huff = os.path.join(dossier_resultats, nom + ".huff")
        taille_huff = huffman.sauvegarder_compresse(chemin_huff, arbre, bits)

        arbre_lu, bits_lus = huffman.charger_compresse(chemin_huff)
        texte_decode = huffman.decoder(bits_lus, arbre_lu)
        assert texte_decode == texte, f"Échec du décodage pour {nom}"

        chemin_decode = os.path.join(dossier_resultats, nom + "_decode.txt")
        with open(chemin_decode, "w", encoding="utf-8", newline="") as fichier:
            fichier.write(texte_decode)

        chemin_dot = os.path.join(dossier_resultats, nom + ".dot")
        huffman.exporter_dot(arbre, chemin_dot)

        taille_originale = os.path.getsize(chemin_txt)
        taille_flux = huffman.taille_octets_flux(bits)
        taux_flux, gain_flux = huffman.calculer_taux(taille_originale, taille_flux)
        taux_fichier, gain_fichier = huffman.calculer_taux(taille_originale, taille_huff)
        taille_octets_bruts = (len(bits) + 7) // 8

        statistiques.append({
            "nom": nom,
            "fichier": "exemples/" + nom + ".txt",
            "caracteres": len(texte),
            "symboles_distincts": len(frequences),
            "taille_originale_octets": taille_originale,
            "bits": len(bits),
            "taille_flux_octets": taille_flux,
            "taille_huff_octets": taille_huff,
            "entete_octets": taille_huff - taille_flux,
            "bits_par_caractere": len(bits) / len(texte),
            "taux_flux": taux_flux,
            "gain_flux": gain_flux,
            "taux_fichier": taux_fichier,
            "gain_fichier": gain_fichier,
            "longueur_min_code": min(len(c) for c in codes.values()),
            "longueur_max_code": max(len(c) for c in codes.values()),
            "longueur_moyenne_code": sum(frequences[c] * len(codes[c]) for c in frequences) / len(texte),
            "codes": {c: codes[c] for c in frequences},
            "frequences": {c: frequences[c] for c in frequences},
        })

        print(
            f"{nom:>12} : {len(texte):>5} car. | {taille_originale:>5} o -> "
            f"{len(bits):>6} bits ({taille_flux:>4} o) | .huff {taille_huff:>5} o | "
            f"gain flux {gain_flux * 100:6.2f} % | gain fichier {gain_fichier * 100:7.2f} %"
        )

    with open(os.path.join(dossier_resultats, "statistiques.json"), "w", encoding="utf-8") as fichier:
        json.dump(statistiques, fichier, ensure_ascii=False, indent=2)

    print("\nRésultats écrits dans :", dossier_resultats)


if __name__ == "__main__":
    main()
