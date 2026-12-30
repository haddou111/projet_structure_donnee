# Script de la vidéo — Codage de Huffman

**Vidéo support :** `video/VIDEO_Huffman_HADDOU_MALAL.mp4` (1 min 37 s, 1920 × 1080, sans son, accélérée ×1,2).  
**Projet :** fin de module — Structures de Données, ENSET Mohammedia.  
**Réalisé par :** HADDOU Outalha & MALAL Yassine — **Encadrante :** Prof. RETAL Sara.

> La vidéo est volontairement **muette**. Chaque étudiant enregistre sa voix par-dessus, avec son téléphone ou un micro, en respectant les plages horaires ci-dessous. La durée totale reste inférieure à 2 minutes.

---

## 1. Répartition entre les deux étudiants

| Temps | Intervenant | Partie |
|---|---|---|
| 0:00 → 0:42 | **HADDOU Outalha** | Introduction, principe du codage, construction de l'arbre |
| 0:42 → 1:37 | **MALAL Yassine** | Table des codes, encodage, décodage, résultats, conclusion |

---

## 2. Partie 1 — HADDOU Outalha (0:00 → 0:42)

| Temps | À dire |
|---|---|
| **0:00 – 0:11** | Bonjour. Je m'appelle HADDOU Outalha, et voici mon binôme MALAL Yassine. Nous vous présentons notre projet de fin de module : l'implémentation du codage de Huffman en Python, pour le module Structures de Données. |
| **0:11 – 0:27** | Le principe est simple : au lieu de coder chaque caractère sur huit bits, Huffman donne un code court aux caractères fréquents et un code long aux caractères rares. Par exemple, le e apparaît neuf fois : son code ne fait que deux bits. À l'inverse, un caractère rare comme le c reçoit cinq bits. |
| **0:27 – 0:42** | Pour construire l'arbre, on compte les fréquences et on place chaque caractère dans un tas min. On fusionne les deux poids les plus faibles jusqu'à obtenir un seul arbre. Enfin, on lit les codes : zéro à gauche, un à droite. Je passe la parole à Yassine. |

**Durée de lecture :** environ 42 secondes — environ 120 mots, à lire sur un rythme soutenu.

---

## 3. Partie 2 — MALAL Yassine (0:42 → 1:37)

| Temps | À dire |
|---|---|
| **0:42 – 0:59** | Merci Haddou. Voici la table des codes obtenue. Pour encoder, on remplace chaque caractère par son code : le e devient dix, l'espace devient un-un-zéro, et le x devient zéro-zéro-zéro. Le texte de trente-sept caractères donne alors cent vingt-sept bits, soit seize octets. |
| **0:59 – 1:13** | Sur la ligne de commande, encoder crée un fichier point huff contenant l'arbre et les bits compressés. Decoder relit ce fichier, parcourt l'arbre bit par bit et retrouve exactement le texte original : la compression est sans perte. |
| **1:13 – 1:27** | Regardons les résultats. Sur le texte long, le flux passe de mille cinq cent treize à huit cent deux octets, soit quarante-sept pour cent de gain. Même avec l'en-tête, le fichier complet reste vingt-quatre pour cent plus petit. |
| **1:27 – 1:37** | Conclusion : le codage de Huffman est simple, rapide et efficace. Il illustre parfaitement l'utilisation des arbres binaires et des tas min en algorithmique. Merci de votre attention. |

**Durée de lecture :** environ 55 secondes — environ 137 mots, à lire sur un rythme soutenu.

---

## 4. Conseils d'enregistrement

- **Enregistrement séparé :** HADDOU enregistre sa partie (0:00 → 0:42), MALAL enregistre la sienne (0:42 → 1:37), puis on assemble les deux voix sur la vidéo muette (CapCut, Clipchamp, Shotcut, etc.).
- **Rythme :** la vidéo a été accélérée ×1,2 ; parler à un rythme légèrement soutenu et limiter les pauses pour rester dans les plages.
- **Qualité du son :** enregistrer dans un endroit calme, micro proche de la bouche ; vérifier le volume avant l'export final.
- **Export final :** format MP4, 1920 × 1080, durée maximale 2 minutes.

---

## 5. Checklist avant l'envoi

- [ ] La vidéo dure **2 minutes maximum** (ici environ 1 min 37 s).
- [ ] HADDOU Outalha et MALAL Yassine sont clairement nommés.
- [ ] Le principe du codage de Huffman est expliqué (codes courts pour les caractères fréquents, codes longs pour les rares).
- [ ] La construction de l'arbre avec le tas min est évoquée.
- [ ] L'encodage et le décodage sont montrés en ligne de commande.
- [ ] Le texte décodé est identique au texte original (compression sans perte).
- [ ] Le taux de compression et le gain sont commentés.
- [ ] Les deux voix sont audibles et bien synchronisées avec l'image.
