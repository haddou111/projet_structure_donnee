# Script de la vidéo de démonstration — Codage de Huffman

**Projet de fin de module — Structures de Données (ENSET Mohammedia)**  
**Réalisé par : HADDOU Outalha & MALLAL Yassine**  
**Encadrante : Prof. RETAL Sara**

> **Durée totale visée : 1 min 55 s (maximum absolu : 2 min 00 s).**  
> Chaque étudiant explique sa partie. Parlez calmement, à environ 140–145 mots par minute.

---

## 1. Répartition du temps

| Temps | Intervenant | Partie | Durée |
|---|---|---|---|
| 0:00 → 0:58 | **HADDOU Outalha** | Principe du codage + construction de l'arbre | 58 s |
| 0:58 → 1:55 | **MALLAL Yassine** | Table des codes, encodage/décodage, taux de compression, conclusion | 57 s |
| 1:55 → 2:00 | — | Marge (ne pas dépasser) | 5 s |

---

## 2. Partie 1 — HADDOU Outalha (0:00 → 0:58)

### Texte à dire (à lire naturellement, sans aller trop vite)

> **[0:00 – 0:10]** Bonjour, je m'appelle HADDOU Outalha, et voici mon binôme MALLAL Yassine. Nous présentons le codage de Huffman, réalisé en Python pour le module Structures de Données.
>
> **[0:10 – 0:30]** Le principe : au lieu de coder chaque caractère sur huit bits, Huffman attribue un code court aux caractères fréquents et un code long aux caractères rares. Dans notre exemple, la lettre e apparaît neuf fois : son code fait deux bits, dix. Les caractères présents une seule fois ont un code de cinq bits.
>
> **[0:30 – 0:58]** Pour construire l'arbre, on compte les fréquences, puis on fusionne les deux poids les plus faibles dans un tas min, jusqu'à obtenir un seul arbre. Ensuite, on lit les codes : zéro à gauche, un à droite. Yassine va maintenant vous montrer l'encodage.

*(Environ 121 mots — durée de lecture : 52 à 58 secondes selon le débit.)*

### Ce qu'il faut montrer à l'écran

| Temps | Écran | Action |
|---|---|---|
| 0:00 – 0:10 | Écran d'accueil ou caméra | Saluer, se présenter avec son binôme. |
| 0:10 – 0:30 | Terminal, résultat de `python huffman.py demo` | Montrer le début : le texte, la table des fréquences, puis faire défiler jusqu'à l'arbre. |
| 0:30 – 0:58 | Toujours le résultat de `demo` | Montrer l'arbre indenté et la table des codes (surligner e → 10 si possible), puis passer la main à Yassine. |

### Commande à préparer avant l'enregistrement

```bash
python huffman.py demo
```

---

## 3. Partie 2 — MALLAL Yassine (0:58 → 1:55)

### Texte à dire (à lire naturellement, sans aller trop vite)

> **[0:58 – 1:14]** Merci Haddou. Une fois les codes obtenus, on remplace chaque caractère par son code binaire : le e devient dix, l'espace devient un-un-zéro, et le x devient zéro-zéro-zéro. Le texte de trente-sept caractères devient un flux de cent vingt-sept bits, soit seize octets.
>
> **[1:14 – 1:35]** Sur la ligne de commande, on lance encoder, puis decoder : le texte reconstruit est exactement identique à l'original. C'est une compression sans perte.
>
> **[1:35 – 1:50]** Sur un texte plus long de mille quatre cent soixante-dix-sept caractères, le flux passe de mille cinq cent treize octets à huit cent deux octets, soit un gain de quarante-sept pour cent. Le fichier complet gagne encore vingt-quatre pour cent.
>
> **[1:50 – 1:55]** Conclusion : le codage de Huffman est simple, rapide et efficace. Merci de votre attention.

*(Environ 119 mots — durée de lecture : 51 à 57 secondes selon le débit.)*

### Ce qu'il faut montrer à l'écran

| Temps | Écran | Action |
|---|---|---|
| 0:58 – 1:14 | Résultat de `demo` (table des codes et flux binaire) | Montrer la table des codes, puis le flux de 127 bits. |
| 1:14 – 1:35 | Terminal | Lancer `python huffman.py encoder exemples/exemple.txt resultats/exemple.huff`, puis `python huffman.py decoder resultats/exemple.huff resultats/exemple_decode.txt`. Montrer le message « Décodage de vérification : OK » et le texte décodé identique à l'original. |
| 1:35 – 1:50 | Terminal | Lancer `python tools/generer_resultats.py` et montrer les trois lignes de synthèse (surtout `texte_long` : 1513 o → 802 o, gain flux 47 %, gain fichier 24,39 %). |
| 1:50 – 1:55 | Plan final (caméra ou écran) | Conclure et remercier. |

### Commandes à préparer avant l'enregistrement

```bash
# Afficher le résumé des trois fichiers de test (lignes courtes et lisibles)
python tools/generer_resultats.py

# Exemple d'encodage puis de décodage sur l'exemple de l'énoncé
python huffman.py encoder exemples/exemple.txt resultats/exemple.huff
python huffman.py decoder resultats/exemple.huff resultats/exemple_decode.txt
```

> **Astuce :** pour ne pas perdre de temps pendant la vidéo, exécutez les commandes une première fois avant d'enregistrer, puis effacez l'écran (`cls` sous Windows) et relancez-les en direct. Si l'affichage est trop long, remontez simplement jusqu'aux lignes utiles.

---

## 4. Conseils de tournage

- **Format :** enregistrement d'écran en 1920 × 1080 (ou 1280 × 720 minimum), avec le terminal en plein écran.
- **Lisibilité :** agrandissez la police du terminal (16 à 18 pt) et utilisez un thème clair ou sombre très contrasté.
- **Dossier de travail :** ouvrez le terminal à la racine du projet (`projet_structure_donnee`) pour que les chemins `exemples/...` et `resultats/...` fonctionnent.
- **Rythme :** parlez lentement et distinctement ; faites une courte pause entre les phrases. Ne dépassez pas 1 min 55 s pour garder une marge sous les 2 minutes.
- **Découpage :** vous pouvez enregistrer chaque partie séparément puis les assembler (CapCut, Clipchamp, Shotcut, etc.) ; coupez les temps morts entre les commandes.
- **Qualité du son :** enregistrez dans un endroit calme, micro proche, et vérifiez le son avant de commencer.
- **Contenu obligatoire :** chacun explique une partie (Haddou : principe et arbre ; Yassine : encodage, décodage et taux). La vidéo montre une simulation réelle avec le programme.

---

## 5. Checklist avant l'envoi

- [ ] La vidéo dure **2 minutes maximum** (idéalement 1 min 50 à 1 min 55).
- [ ] HADDOU Outalha et MALLAL Yassine apparaissent ou sont clairement nommés.
- [ ] Le principe du codage de Huffman est expliqué (codes courts pour les caractères fréquents, codes longs pour les rares).
- [ ] La construction de l'arbre avec le tas min est évoquée.
- [ ] L'encodage et le décodage sont montrés en ligne de commande.
- [ ] Le texte décodé est identique au texte original (compression sans perte).
- [ ] Le taux de compression / gain est commenté.
- [ ] Le son est audible et l'écran est lisible.
