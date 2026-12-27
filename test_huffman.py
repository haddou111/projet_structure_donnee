#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests automatiques du module huffman.py.

Lancement : python -m unittest test_huffman -v
"""

import os
import tempfile
import unittest

import huffman


class TestHuffman(unittest.TestCase):

    def test_frequences_exemple(self):
        texte = "je veux et j'exige d'exquises excuses"
        frequences = huffman.analyser_frequences(texte)
        self.assertEqual(sum(frequences.values()), 37)
        self.assertEqual(frequences["e"], 9)
        self.assertEqual(frequences[" "], 5)
        self.assertEqual(frequences["s"], 4)
        self.assertEqual(len(frequences), 14)

    def test_aller_retour_plusieurs_textes(self):
        textes = [
            "je veux et j'exige d'exquises excuses",
            "Les structures de données sont essentielles !",
            "a",
            "aaaaaaaaaaaa",
            "abc",
            "Ligne 1\nLigne 2\tavec tabulation",
            "Caractères spéciaux : @#$%^&*()_+-=[]{}|;:,'\"<>?",
            "Élève à l'école : déjà vu, où ça ?",
            "",
        ]
        for texte in textes:
            with self.subTest(texte=texte):
                frequences = huffman.analyser_frequences(texte)
                arbre = huffman.construire_arbre(frequences)
                codes = huffman.generer_codes(arbre)
                bits = huffman.encoder(texte, codes)
                self.assertEqual(huffman.decoder(bits, arbre), texte)

    def test_codes_sans_prefixe(self):
        texte = "les structures de donnees sont importantes"
        arbre = huffman.construire_arbre(huffman.analyser_frequences(texte))
        codes = list(huffman.generer_codes(arbre).values())
        for i, code1 in enumerate(codes):
            for j, code2 in enumerate(codes):
                if i != j:
                    self.assertFalse(code1.startswith(code2), (code1, code2))

    def test_longueur_flux(self):
        texte = "les structures de donnees sont importantes"
        frequences = huffman.analyser_frequences(texte)
        arbre = huffman.construire_arbre(frequences)
        codes = huffman.generer_codes(arbre)
        bits = huffman.encoder(texte, codes)
        longueur_attendue = sum(frequences[c] * len(codes[c]) for c in frequences)
        self.assertEqual(len(bits), longueur_attendue)

    def test_fichier_compresse_aller_retour(self):
        texte = "Les structures de données sont au cœur de l'informatique."
        frequences = huffman.analyser_frequences(texte)
        arbre = huffman.construire_arbre(frequences)
        bits = huffman.encoder(texte, huffman.generer_codes(arbre))

        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "test.huff")
            taille = huffman.sauvegarder_compresse(chemin, arbre, bits)
            self.assertEqual(taille, os.path.getsize(chemin))
            arbre_lu, bits_lus = huffman.charger_compresse(chemin)
            self.assertEqual(huffman.decoder(bits_lus, arbre_lu), texte)

    def test_fichier_invalide(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "invalide.huff")
            with open(chemin, "wb") as fichier:
                fichier.write(b"PAS_HUFFMAN")
            with self.assertRaises(ValueError):
                huffman.charger_compresse(chemin)

    def test_taux_de_compression(self):
        taux, gain = huffman.calculer_taux(100, 40)
        self.assertAlmostEqual(taux, 0.40)
        self.assertAlmostEqual(gain, 0.60)
        self.assertEqual(huffman.calculer_taux(0, 10), (0.0, 0.0))

    def test_texte_vide(self):
        frequences = huffman.analyser_frequences("")
        arbre = huffman.construire_arbre(frequences)
        self.assertIsNone(arbre)
        self.assertEqual(huffman.generer_codes(arbre), {})
        self.assertEqual(huffman.encoder("", {}), "")
        self.assertEqual(huffman.decoder("", arbre), "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
