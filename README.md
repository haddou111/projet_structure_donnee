# Projet de fin de module — Implémentation du Codage de Huffman

**Module :** Structures de Données — ENSET Mohammedia  
**Encadrante :** Prof. RETAL Sara  
**Réalisé par :** HADDOU Outalha & MALAL Yassine  
**Année universitaire :** 2026 – 2027

Ce projet implémente le **codage de Huffman** en Python, sans bibliothèque de compression externe :
analyse des fréquences, construction de l'arbre avec un tas min (`heapq`), génération des codes,
encodage binaire, décodage et calcul du taux de compression.

---

## 1. Contenu du projet

| Élément | Description |
|---|---|
| `huffman.py` | Programme principal en ligne de commande (bibliothèque standard uniquement). |
| `test_huffman.py` | 8 tests unitaires automatisés (`unittest`). |
| `exemples/` | Textes d'entrée : `exemple.txt`, `texte_long.txt`, `texte_repete.txt`. |
| `resultats/` | Fichiers `.huff`, textes décodés, arbres `.dot` et `statistiques.json`. |
| `rapport/RAPPORT_Huffman_HADDOU_MALAL.pdf` | Rapport final au format PDF. |
| `rapport/RAPPORT_Huffman_HADDOU_MALAL.docx` | Version éditable du rapport. |
| `rapport/images/` | Figures du rapport (arbre de Huffman, schéma, graphique). |
| `video/VIDEO_Huffman_HADDOU_MALAL.mp4` | Vidéo d'animation Manim (1 min 37 s, 1080p, **sans son**, accélérée ×1,2). |
| `video/README.md` | Découpage, minutage et commande de régénération de la vidéo. |
| `presentation/index.html` | Présentation HTML interactive en 7 diapositives (contrôlable au clavier, avec notes de l'orateur). |
| `SCRIPT_VIDEO.md` | Scripts de la vidéo de démonstration (HADDOU Outalha et MALAL Yassine). |
| `tools/` | Scripts de génération des résultats, des figures et du rapport. |

---

## 2. Utilisation rapide

Le programme principal ne nécessite **aucune installation** : Python 3.10+ suffit.

```bash
# Démonstration complète sur l'exemple de l'énoncé
python huffman.py demo

# Compresser un fichier texte en fichier .huff
python huffman.py encoder exemples/texte_long.txt resultats/texte_long.huff

# Décompresser un fichier .huff
python huffman.py decoder resultats/texte_long.huff resultats/texte_long_decode.txt

# Exporter l'arbre au format Graphviz (.dot)
python huffman.py dot exemples/texte_long.txt resultats/arbre.dot

# Lancer les tests unitaires
python -m unittest test_huffman -v
```

> Sous Windows, si les accents s'affichent mal dans le terminal, utilisez `python -X utf8 huffman.py demo`
> ou exécutez `chcp 65001` avant la commande.

---

## 3. Résultats obtenus

| Fichier | Caractères | Original (octets) | Flux (bits) | Flux (octets) | Fichier .huff (octets) | Gain flux | Gain fichier complet |
|---|---:|---:|---:|---:|---:|---:|---:|
| `exemple.txt` | 37 | 37 | 127 | 16 | 111 | 56,76 % | −200,00 % |
| `texte_long.txt` | 1 477 | 1 513 | 6 410 | 802 | 1 144 | 46,99 % | 24,39 % |
| `texte_repete.txt` | 995 | 995 | 3 633 | 455 | 569 | 54,27 % | 42,81 % |

- `Taux de compression = taille compressée / taille originale`
- `Gain = 1 − Taux`

Sur l'exemple (très court), l'en-tête contenant l'arbre pèse plus lourd que le texte compressé :
c'est pourquoi le gain du fichier complet est négatif. Sur les fichiers plus longs, la compression
devient réellement avantageuse.

---

## 4. Format du fichier `.huff`

```text
HUFF1
<longueur du JSON de l'arbre>
<arbre sérialisé en JSON>
<nombre exact de bits du flux>
<octets compressés>
```

L'arbre est sérialisé récursivement : une feuille est représentée par son caractère, un nœud
interne par `[gauche, droite]`. Le nombre exact de bits permet d'ignorer les zéros de bourrage du
dernier octet au décodage.

---

## 5. Régénérer les résultats, les figures et le rapport

Les scripts de génération utilisent `matplotlib`, `python-docx` et Microsoft Word (pour l'export
PDF). Le programme `huffman.py` lui-même reste indépendant de ces outils.

```bash
python tools/generer_resultats.py   # recrée resultats/ et statistiques.json
python tools/generer_images.py      # recrée les figures du rapport
python tools/generer_rapport.py     # recrée le rapport DOCX puis PDF
```

---

## 6. Présentation HTML interactive

Ouvrez `presentation/index.html` dans un navigateur pour lancer une présentation en 7 diapositives
reprenant le contenu de la vidéo. Elle fonctionne hors ligne et se contrôle au clavier :
`←` / `→` ou `Espace` pour naviguer, `F` pour le plein écran, `N` pour afficher les notes de
l'orateur (script de HADDOU et de MALAL). Voir `presentation/README.md` pour plus de détails.

---

## 7. Ressources et références

- Énoncé du projet et cours de Structures de Données, Prof. RETAL Sara, ENSET Mohammedia.
- Documentation Python : `heapq`, `json` — https://docs.python.org/fr/3/library/
- David A. Huffman, *A Method for the Construction of Minimum-Redundancy Codes*, 1952.
- Thomas H. Cormen et al., *Introduction to Algorithms*, MIT Press.
- Wikipédia, « Codage de Huffman » — https://fr.wikipedia.org/wiki/Codage_de_Huffman
- Manim Community (animation de la vidéo de démonstration) — https://www.manim.community/
- Assistant IA DeepSeek (via OpenCode), utilisé comme aide à la génération du code, aux tests, à
  la rédaction du rapport et à l'animation vidéo ; contenu relu, compris et validé par les auteurs.
