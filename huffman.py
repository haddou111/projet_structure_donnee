#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Projet de fin de module - Structures de données (ENSET Mohammedia)
Implémentation du codage de Huffman (compression sans perte)

Auteurs : HADDOU Outalha & MALLAL Yassine
Encadrante : Prof. RETAL Sara

Le programme implémente :
  1. l'analyse des fréquences d'un texte ;
  2. la construction de l'arbre de Huffman à l'aide d'un tas binaire (heapq) ;
  3. la génération de la table des codes binaires ;
  4. l'encodage d'un texte en flux binaire et l'écriture d'un fichier .huff ;
  5. le décodage d'un fichier .huff par parcours de l'arbre ;
  6. le calcul du taux de compression et du gain ;
  7. une exportation optionnelle de l'arbre au format Graphviz (.dot).

Utilisation (ligne de commande) :
    python huffman.py demo
    python huffman.py encoder exemples/texte_long.txt resultats/texte_long.huff
    python huffman.py decoder resultats/texte_long.huff resultats/texte_long_decode.txt
    python huffman.py dot exemples/texte_long.txt resultats/arbre.dot
"""

from __future__ import annotations

import heapq
import json
import os
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


# ============================================================================
# 1. STRUCTURE DE DONNÉES : NOEUD DE L'ARBRE DE HUFFMAN
# ============================================================================

@dataclass
class Noeud:
    """Représente un noeud (feuille ou noeud interne) de l'arbre de Huffman.

    - Pour une feuille : `caractere` contient le symbole et `frequence` son poids.
    - Pour un noeud interne : `caractere` vaut None et `frequence` est la somme
      des poids de ses deux enfants.
    """
    caractere: Optional[str] = None
    frequence: int = 0
    gauche: Optional["Noeud"] = None
    droite: Optional["Noeud"] = None

    @property
    def est_feuille(self) -> bool:
        """Vrai si le noeud ne possède aucun enfant (c'est donc un symbole)."""
        return self.gauche is None and self.droite is None


# ============================================================================
# 2. ANALYSE DES FRÉQUENCES
# ============================================================================

def analyser_frequences(texte: str) -> Dict[str, int]:
    """Compte le nombre d'apparitions de chaque caractère du texte.

    Un dictionnaire Python joue le rôle d'un tableau associatif : pour l'ASCII
    il équivaut à un tableau de 256 cases, mais il fonctionne aussi avec les
    caractères Unicode (accents, symboles, etc.).

    Le résultat est trié par fréquence décroissante puis par ordre alphabétique,
    ce qui rend la construction de l'arbre reproductible.
    """
    frequences: Dict[str, int] = {}
    for caractere in texte:
        frequences[caractere] = frequences.get(caractere, 0) + 1
    return dict(sorted(frequences.items(), key=lambda item: (-item[1], item[0])))


# ============================================================================
# 3. CONSTRUCTION DE L'ARBRE DE HUFFMAN (TAS BINAIRE / MIN-HEAP)
# ============================================================================

def construire_arbre(frequences: Dict[str, int]) -> Optional[Noeud]:
    """Construit l'arbre de Huffman à partir d'un dictionnaire de fréquences.

    Algorithme :
      - créer une feuille pour chaque caractère et l'insérer dans un tas min ;
      - tant qu'il reste plus d'un arbre dans le tas :
          * extraire les deux noeuds de plus faible poids ;
          * créer un noeud parent dont ils sont les enfants ;
          * réinsérer le parent dans le tas ;
      - la racine de l'arbre est le dernier noeud restant.

    Le tas contient des triplets (fréquence, ordre_creation, noeud). Le champ
    `ordre_creation` est un compteur unique qui évite de comparer directement
    des objets Noeud lorsque deux fréquences sont égales.
    """
    if not frequences:
        return None

    tas: List[Tuple[int, int, Noeud]] = []
    compteur = 0

    # Une feuille par caractère.
    for caractere, frequence in frequences.items():
        noeud = Noeud(caractere=caractere, frequence=frequence)
        heapq.heappush(tas, (frequence, compteur, noeud))
        compteur += 1

    # Fusion successive des deux arbres de plus faible poids.
    while len(tas) > 1:
        freq_gauche, _, gauche = heapq.heappop(tas)
        freq_droite, _, droite = heapq.heappop(tas)

        parent = Noeud(
            caractere=None,
            frequence=freq_gauche + freq_droite,
            gauche=gauche,
            droite=droite,
        )
        heapq.heappush(tas, (parent.frequence, compteur, parent))
        compteur += 1

    return tas[0][2]


# ============================================================================
# 4. GÉNÉRATION DE LA TABLE DES CODES
# ============================================================================

def generer_codes(arbre: Optional[Noeud]) -> Dict[str, str]:
    """Génère le code binaire de chaque caractère en parcourant l'arbre.

    Convention : un déplacement vers l'enfant gauche ajoute un '0', un
    déplacement vers l'enfant droit ajoute un '1'. Chaque feuille correspond à
    un caractère : le chemin racine -> feuille est son code.

    Le parcours est effectué une seule fois (approche améliorée demandée dans
    l'énoncé) : on obtient directement un dictionnaire caractère -> code.
    """
    codes: Dict[str, str] = {}

    if arbre is None:
        return codes

    def parcourir(noeud: Noeud, code: str) -> None:
        if noeud.est_feuille:
            # Cas particulier d'un texte formé d'un seul symbole répété :
            # on lui attribue le code "0" pour que le décodage fonctionne.
            codes[noeud.caractere] = code if code else "0"
            return
        parcourir(noeud.gauche, code + "0")
        parcourir(noeud.droite, code + "1")

    parcourir(arbre, "")
    return codes


# ============================================================================
# 5. ENCODAGE ET DÉCODAGE
# ============================================================================

def encoder(texte: str, codes: Dict[str, str]) -> str:
    """Remplace chaque caractère du texte par son code Huffman.

    Retourne une chaîne de caractères composée uniquement de '0' et de '1'.
    """
    return "".join(codes[caractere] for caractere in texte)


def decoder(bits: str, arbre: Optional[Noeud]) -> str:
    """Décode un flux binaire en parcourant l'arbre de Huffman.

    On lit les bits un par un :
      - '0' : on descend dans le sous-arbre gauche ;
      - '1' : on descend dans le sous-arbre droit ;
      - dès qu'on atteint une feuille, on écrit son caractère et on revient
        à la racine pour lire la suite du flux.
    """
    if arbre is None or not bits:
        return ""

    # Arbre réduit à une seule feuille (texte composé d'un seul symbole).
    if arbre.est_feuille:
        return arbre.caractere * len(bits)

    resultat: List[str] = []
    noeud = arbre

    for bit in bits:
        if bit == "0":
            noeud = noeud.gauche
        elif bit == "1":
            noeud = noeud.droite
        else:
            raise ValueError("Le flux binaire ne doit contenir que des 0 et des 1.")

        if noeud is None:
            raise ValueError("Flux binaire invalide : chemin inexistant dans l'arbre.")

        if noeud.est_feuille:
            resultat.append(noeud.caractere)
            noeud = arbre

    return "".join(resultat)


# ============================================================================
# 6. CONVERSION BITS <-> OCTETS ET FORMAT DE FICHIER .HUFF
# ============================================================================

def bits_vers_octets(bits: str) -> Tuple[bytes, int]:
    """Regroupe les bits par paquets de 8 (dernier octet complété par des 0).

    Retourne (données_binaires, nombre_de_bits_de_remplissage).
    """
    remplissage = (8 - len(bits) % 8) % 8
    bits_completes = bits + "0" * remplissage
    octets = bytes(
        int(bits_completes[i:i + 8], 2)
        for i in range(0, len(bits_completes), 8)
    )
    return octets, remplissage


def octets_vers_bits(donnees: bytes, nombre_de_bits: int) -> str:
    """Reconstruit la chaîne de bits à partir des octets et de sa longueur."""
    bits = "".join(f"{octet:08b}" for octet in donnees)
    return bits[:nombre_de_bits]


def serialiser_arbre(noeud: Optional[Noeud]):
    """Convertit l'arbre en structure JSON : feuille = caractère, sinon [g, d]."""
    if noeud is None:
        return None
    if noeud.est_feuille:
        return noeud.caractere
    return [serialiser_arbre(noeud.gauche), serialiser_arbre(noeud.droite)]


def deserialiser_arbre(donnees) -> Optional[Noeud]:
    """Reconstruit un arbre de Huffman à partir de la structure JSON."""
    if donnees is None:
        return None
    if isinstance(donnees, str):
        return Noeud(caractere=donnees, frequence=0)
    gauche = deserialiser_arbre(donnees[0])
    droite = deserialiser_arbre(donnees[1])
    return Noeud(frequence=0, gauche=gauche, droite=droite)


def sauvegarder_compresse(chemin: str, arbre: Optional[Noeud], bits: str) -> int:
    """Écrit un fichier compressé .huff et retourne sa taille en octets.

    Format du fichier :
        HUFF1\\n
        <longueur_json>\\n
        <arbre_serialise_en_json>\\n
        <nombre_de_bits>\\n
        <octets_compresses>
    """
    arbre_json = json.dumps(
        serialiser_arbre(arbre), ensure_ascii=True, separators=(",", ":")
    ).encode("ascii")
    donnees, _ = bits_vers_octets(bits)

    entete = (
        b"HUFF1\n"
        + str(len(arbre_json)).encode("ascii") + b"\n"
        + arbre_json + b"\n"
        + str(len(bits)).encode("ascii") + b"\n"
    )

    dossier = os.path.dirname(os.path.abspath(chemin))
    os.makedirs(dossier, exist_ok=True)
    with open(chemin, "wb") as fichier:
        fichier.write(entete + donnees)

    return os.path.getsize(chemin)


def charger_compresse(chemin: str) -> Tuple[Optional[Noeud], str]:
    """Lit un fichier .huff et retourne (arbre, flux_de_bits)."""
    with open(chemin, "rb") as fichier:
        contenu = fichier.read()

    try:
        magic, _, reste = contenu.partition(b"\n")
        if magic != b"HUFF1":
            raise ValueError("Format de fichier non reconnu (en-tête HUFF1 attendu).")

        taille_json_txt, _, reste = reste.partition(b"\n")
        taille_json = int(taille_json_txt.decode("ascii"))
        arbre_json = reste[:taille_json]
        reste = reste[taille_json + 1:]

        nb_bits_txt, _, donnees = reste.partition(b"\n")
        nb_bits = int(nb_bits_txt.decode("ascii"))

        arbre = deserialiser_arbre(json.loads(arbre_json.decode("ascii")))
        bits = octets_vers_bits(donnees, nb_bits)
        return arbre, bits
    except (ValueError, IndexError, json.JSONDecodeError) as erreur:
        raise ValueError(f"Fichier compressé invalide : {erreur}") from erreur


# ============================================================================
# 7. CALCUL DU TAUX DE COMPRESSION
# ============================================================================

def calculer_taux(taille_originale: int, taille_compressee: int) -> Tuple[float, float]:
    """Retourne (taux_de_compression, gain) selon les formules de l'énoncé.

    taux = taille compressée / taille originale
    gain = 1 - taux        (en pourcentage : gain * 100)
    """
    if taille_originale <= 0:
        return 0.0, 0.0
    taux = taille_compressee / taille_originale
    return taux, 1.0 - taux


def taille_octets_flux(bits: str) -> int:
    """Nombre d'octets nécessaires pour stocker le flux binaire (sans en-tête)."""
    return (len(bits) + 7) // 8


# ============================================================================
# 8. AFFICHAGE (CONSOLE)
# ============================================================================

def formater_caractere(caractere: str) -> str:
    """Retourne une représentation lisible d'un caractère spécial."""
    if caractere == " ":
        return "␣ (espace)"
    if caractere == "\n":
        return "\\n (saut de ligne)"
    if caractere == "\t":
        return "\\t (tabulation)"
    if caractere == "'":
        return "' (apostrophe)"
    return caractere


def afficher_frequences(frequences: Dict[str, int]) -> None:
    """Affiche le tableau des fréquences trié."""
    print("\n--- Fréquences des caractères ---")
    print(f"{'Caractère':<20}{'Occurrences':>12}")
    print("-" * 34)
    for caractere, frequence in frequences.items():
        print(f"{formater_caractere(caractere):<20}{frequence:>12}")


def afficher_table_codes(codes: Dict[str, str], frequences: Dict[str, int]) -> None:
    """Affiche la table des codes de Huffman."""
    print("\n--- Table des codes de Huffman ---")
    print(f"{'Caractère':<20}{'Fréquence':>10}{'Code':>12}{'Longueur':>10}")
    print("-" * 54)
    for caractere, code in codes.items():
        print(
            f"{formater_caractere(caractere):<20}"
            f"{frequences[caractere]:>10}"
            f"{code:>12}"
            f"{len(code):>10}"
        )


def afficher_arbre(noeud: Optional[Noeud], prefixe: str = "",
                   etiquette_branche: str = "", est_dernier: bool = True,
                   est_racine: bool = True) -> None:
    """Affiche l'arbre de Huffman sous forme indentée dans la console."""
    if noeud is None:
        return

    if est_racine:
        print(f"Racine [{noeud.frequence}]")
    else:
        connecteur = "└── " if est_dernier else "├── "
        if noeud.est_feuille:
            contenu = f"{formater_caractere(noeud.caractere)} ({noeud.frequence})"
        else:
            contenu = f"[{noeud.frequence}]"
        print(f"{prefixe}{connecteur}{etiquette_branche} {contenu}")

    if noeud.est_feuille:
        return

    # Un noeud interne possède toujours deux enfants : le gauche (0) n'est pas
    # le dernier, le droit (1) l'est.
    nouveau_prefixe = prefixe if est_racine else prefixe + ("    " if est_dernier else "│   ")
    afficher_arbre(noeud.gauche, nouveau_prefixe, "0 →", False, False)
    afficher_arbre(noeud.droite, nouveau_prefixe, "1 →", True, False)


def afficher_bilan(texte: str, bits: str, taille_fichier: int) -> None:
    """Affiche le bilan de compression (flux binaire et fichier complet)."""
    taille_originale = len(texte.encode("utf-8"))
    taille_flux = taille_octets_flux(bits)
    taux_flux, gain_flux = calculer_taux(taille_originale, taille_flux)
    taux_fichier, gain_fichier = calculer_taux(taille_originale, taille_fichier)

    print("\n--- Bilan de compression ---")
    print(f"Nombre de caractères      : {len(texte)}")
    print(f"Taille originale (UTF-8)  : {taille_originale} octets")
    print(f"Flux binaire              : {len(bits)} bits = {taille_flux} octets")
    print(f"Taille du fichier .huff   : {taille_fichier} octets (en-tête et arbre inclus)")
    print(f"Taux (flux seul)          : {taux_flux:.4f}  ({taux_flux * 100:.2f} %)")
    print(f"Gain (flux seul)          : {gain_flux * 100:.2f} %")
    print(f"Taux (fichier complet)    : {taux_fichier:.4f}  ({taux_fichier * 100:.2f} %)")
    print(f"Gain (fichier complet)    : {gain_fichier * 100:.2f} %")
    print("Rappel : taux = taille compressée / taille originale ; gain = 1 - taux.")


# ============================================================================
# 9. EXPORT GRAPHVIZ (EXTENSION)
# ============================================================================

def exporter_dot(arbre: Optional[Noeud], chemin: str) -> None:
    """Exporte l'arbre au format Graphviz DOT (visualisation optionnelle)."""
    lignes = ["digraph ArbreHuffman {", '  node [fontname="Arial", style="filled"];']

    def parcourir(noeud: Optional[Noeud], identifiant: str) -> None:
        if noeud is None:
            return
        if noeud.est_feuille:
            etiquette = formater_caractere(noeud.caractere).replace('"', '\\"')
            lignes.append(
                f'  {identifiant} [label="{etiquette}\\n({noeud.frequence})", '
                f'fillcolor="#D5E8D4"];'
            )
            return

        lignes.append(
            f'  {identifiant} [label="{noeud.frequence}", fillcolor="#DAE8FC", shape=circle];'
        )
        if noeud.gauche is not None:
            lignes.append(f'  {identifiant} -> {identifiant}L [label="0"];')
            parcourir(noeud.gauche, identifiant + "L")
        if noeud.droite is not None:
            lignes.append(f'  {identifiant} -> {identifiant}R [label="1"];')
            parcourir(noeud.droite, identifiant + "R")

    parcourir(arbre, "N")
    lignes.append("}")
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.write("\n".join(lignes) + "\n")


# ============================================================================
# 10. INTERFACE EN LIGNE DE COMMANDE
# ============================================================================

TEXTE_EXEMPLE = "je veux et j'exige d'exquises excuses"


def executer_demo() -> None:
    """Exécute la démonstration complète sur l'exemple de l'énoncé."""
    texte = TEXTE_EXEMPLE
    print("=" * 70)
    print("DÉMONSTRATION DU CODAGE DE HUFFMAN")
    print("=" * 70)
    print(f'Texte : "{texte}" ({len(texte)} caractères)')

    frequences = analyser_frequences(texte)
    afficher_frequences(frequences)

    arbre = construire_arbre(frequences)
    print("\n--- Arbre de Huffman (0 = gauche, 1 = droite) ---")
    afficher_arbre(arbre)

    codes = generer_codes(arbre)
    afficher_table_codes(codes, frequences)

    bits = encoder(texte, codes)
    print(f"\nFlux binaire ({len(bits)} bits) :\n{bits}")

    texte_decode = decoder(bits, arbre)
    print(f"\nTexte décodé : {texte_decode}")
    print("Vérification :", "OK (texte identique)" if texte_decode == texte else "ÉCHEC")

    # Taille du fichier .huff que produirait la sauvegarde (sans l'écrire).
    arbre_json = json.dumps(
        serialiser_arbre(arbre), ensure_ascii=True, separators=(",", ":")
    ).encode("ascii")
    taille_fichier = (
        len(b"HUFF1\n") + len(str(len(arbre_json))) + 1 + len(arbre_json) + 1
        + len(str(len(bits))) + 1 + taille_octets_flux(bits)
    )
    afficher_bilan(texte, bits, taille_fichier)


def executer_encoder(fichier_entree: str, fichier_sortie: Optional[str] = None) -> None:
    """Compresse un fichier texte en fichier .huff."""
    with open(fichier_entree, "r", encoding="utf-8") as fichier:
        texte = fichier.read()

    if not texte:
        raise ValueError("Le fichier d'entrée est vide : rien à compresser.")

    if fichier_sortie is None:
        base, _ = os.path.splitext(fichier_entree)
        fichier_sortie = base + ".huff"

    frequences = analyser_frequences(texte)
    arbre = construire_arbre(frequences)
    codes = generer_codes(arbre)
    bits = encoder(texte, codes)

    # Vérification avant écriture : le texte doit être récupérable à l'identique.
    if decoder(bits, arbre) != texte:
        raise RuntimeError("Erreur interne : le décodage ne restitue pas le texte.")

    taille_fichier = sauvegarder_compresse(fichier_sortie, arbre, bits)

    print(f"Fichier d'entrée  : {fichier_entree}")
    print(f"Fichier compressé : {fichier_sortie}")
    afficher_frequences(frequences)
    afficher_table_codes(codes, frequences)
    print(f"\nFlux binaire ({len(bits)} bits) :\n{bits}")
    afficher_bilan(texte, bits, taille_fichier)
    print("\nDécodage de vérification : OK (texte identique)")


def executer_decoder(fichier_entree: str, fichier_sortie: Optional[str] = None) -> None:
    """Décompresse un fichier .huff vers un fichier texte."""
    arbre, bits = charger_compresse(fichier_entree)
    texte = decoder(bits, arbre)

    if fichier_sortie is None:
        base, _ = os.path.splitext(fichier_entree)
        fichier_sortie = base + "_decode.txt"

    with open(fichier_sortie, "w", encoding="utf-8", newline="") as fichier:
        fichier.write(texte)

    print(f"Fichier compressé  : {fichier_entree}")
    print(f"Flux lu            : {len(bits)} bits")
    print(f"Texte décodé       : {len(texte)} caractères")
    print(f"Fichier de sortie  : {fichier_sortie}")
    extrait = texte if len(texte) <= 120 else texte[:120] + "..."
    print(f'Aperçu : "{extrait}"')


def afficher_aide() -> None:
    """Affiche l'aide de l'outil en ligne de commande."""
    print(
        "Utilisation :\n"
        "  python huffman.py demo\n"
        "  python huffman.py encoder <fichier.txt> [fichier.huff]\n"
        "  python huffman.py decoder <fichier.huff> [fichier.txt]\n"
        "  python huffman.py dot <fichier.txt> <fichier.dot>\n"
    )


def main(argv: Optional[List[str]] = None) -> int:
    """Point d'entrée de l'application en ligne de commande."""
    arguments = list(sys.argv[1:] if argv is None else argv)

    if not arguments or arguments[0] in ("-h", "--help", "aide"):
        afficher_aide()
        return 0

    commande = arguments[0].lower()

    try:
        if commande == "demo":
            executer_demo()
        elif commande == "encoder":
            if len(arguments) < 2:
                afficher_aide()
                return 1
            executer_encoder(arguments[1], arguments[2] if len(arguments) > 2 else None)
        elif commande == "decoder":
            if len(arguments) < 2:
                afficher_aide()
                return 1
            executer_decoder(arguments[1], arguments[2] if len(arguments) > 2 else None)
        elif commande == "dot":
            if len(arguments) < 3:
                afficher_aide()
                return 1
            with open(arguments[1], "r", encoding="utf-8") as fichier:
                texte = fichier.read()
            arbre = construire_arbre(analyser_frequences(texte))
            exporter_dot(arbre, arguments[2])
            print(f"Arbre exporté au format Graphviz : {arguments[2]}")
        else:
            print(f"Commande inconnue : {commande}\n")
            afficher_aide()
            return 1
    except (OSError, ValueError, RuntimeError) as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
