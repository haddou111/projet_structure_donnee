# Vidéo de démonstration — Codage de Huffman

**Fichier final :** `VIDEO_Huffman_HADDOU_MALAL.mp4`  
**Caractéristiques :** 1920 × 1080, 30 images/s, 1 min 37 s, **sans son** (aucune piste audio), accélérée ×1,2 pour un visionnage plus dynamique.  
**Réalisation :** HADDOU Outalha & MALAL Yassine — ENSET Mohammedia.

La vidéo a été réalisée avec **Manim Community** (bibliothèque d'animation Python).
Elle est volontairement muette : chacun enregistre ensuite sa voix par-dessus en suivant
le script et le minutage ci-dessous.

## Découpage et prise de parole

| Temps | Intervenant | Contenu à l'écran |
|---|---|---|
| 0:00 → 0:11 | HADDOU Outalha | Titre, binôme, thème du projet |
| 0:11 → 0:27 | HADDOU Outalha | Principe : codes courts / codes longs, exemple `e → 10` et `c → 01010` |
| 0:27 → 0:42 | HADDOU Outalha | Construction de l'arbre avec un tas min (`heapq`), lecture 0 = gauche / 1 = droite |
| 0:42 → 0:59 | MALAL Yassine | Table des codes, encodage, flux de 127 bits = 16 octets |
| 0:59 → 1:13 | MALAL Yassine | Terminal : `encoder` puis `decoder`, compression sans perte |
| 1:13 → 1:27 | MALAL Yassine | Taux de compression : 1 513 o → 802 o (flux) et 1 144 o (fichier `.huff`) |
| 1:27 → 1:37 | MALAL Yassine | Conclusion et remerciements |

Le texte de chaque section (pour une narration enregistrée par les étudiants) se trouve dans
`minutage.json`, et une version complète du discours est dans `../SCRIPT_VIDEO.md`.

## Régénérer la vidéo (facultatif)

Prérequis : `manim` (Manim Community) et `ffmpeg`.

```bash
# Rendre les 7 scènes en 1080p / 30 i/s
for scene in IntroScene PrincipeScene ArbreScene EncodageScene DecodageScene ResultatsScene ConclusionScene; do
  manim render -r 1920,1080 --fps 30 --media_dir video/manim_media video/video_huffman.py "$scene"
done
```

Les clips obtenus sont dans `video/manim_media/videos/video_huffman/1080p30/`. Il suffit ensuite
de les assembler dans l'ordre (`intro`, `principe`, `arbre`, `encodage`, `decodage`, `resultats`,
`conclusion`), puis d'accélérer la vidéo de 20 % avec `ffmpeg` :

```bash
ffmpeg -f concat -safe 0 -i liste.txt -vf "setpts=PTS/1.2,fps=30" -an \
       -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart \
       video/VIDEO_Huffman_HADDOU_MALAL.mp4
```

L'option `-an` garantit une vidéo sans piste audio et `setpts=PTS/1.2` applique
l'accélération ×1,2 (durée finale : 1 min 37 s).
