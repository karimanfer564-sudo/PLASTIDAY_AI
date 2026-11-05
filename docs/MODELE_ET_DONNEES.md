# Passer de la démonstration générale à une inspection industrielle

## Avant tout entraînement : questions à renseigner

Avez-vous chacun des éléments suivants ? Aucun n'a été transmis avec cette livraison.

| Élément | Votre réponse et emplacement |
|---|---|
| Images de produits conformes, dans des conditions variées | À renseigner |
| Images de produits défectueux | À renseigner |
| Définitions métier et gravité des défauts recherchés | À faire valider par le responsable qualité |
| Annotations existantes : boîtes, masques ou étiquettes d'image | À renseigner |
| Dataset déjà organisé au format YOLO | À renseigner |
| Modèle `.pt` déjà entraîné, version et classes | À renseigner |
| Droit d'utiliser les images pour le projet et la soutenance | À vérifier |
| Images de test indépendantes, jamais utilisées pour entraîner | À renseigner |

Un `.pt` fourni pourra être inspecté pour connaître sa tâche et ses classes ; ses
performances ne pourront pas être confirmées sans images annotées représentatives.

## 1. Définir le problème avec l'entreprise

Choisir un produit et une étape d'observation. Faire décrire par un responsable ce
qui constitue un défaut visuellement observable, à partir d'exemples réels. Distinguer
les défauts visibles de propriétés que la photographie ne permet pas d'établir
(étanchéité, composition, résistance, dimensions sans calibration).

Écrire une fiche par défaut : nom, définition, critères d'annotation, cas limite,
gravité, conditions de visibilité et action humaine attendue. Aucun nom de défaut
prérempli dans ce projet ne constitue une spécification officielle de PLASTIDAY.

## 2. Recueillir les images

Recueillir produits conformes et non conformes, plusieurs lots, couleurs, angles,
éclairages et appareils correspondant au futur usage. Inclure des cas difficiles :
reflets, fond perturbant, défauts petits, pièces partiellement visibles, images floues.
Documenter ces conditions, sans introduire d'information inutile dans les photographies.

Il n'existe pas de nombre universel garantissant un modèle fiable. Le nombre nécessaire
dépend des variations, de la rareté des défauts et des erreurs acceptables. Commencer
par un lot pilote vérifié puis analyser ce qui manque avant d'élargir.

## 3. Choisir la bonne tâche

| Situation | Méthode à envisager | Pourquoi |
|---|---|---|
| Défauts localisables par rectangles | Détection d'objets | Localisation et catégorie visibles |
| Contours fins, zones irrégulières, fissures complexes | Segmentation | Masques plus précis que rectangles |
| Une étiquette globale par image et cadrage très contrôlé | Classification | Décision au niveau de l'image ; pas de localisation native |
| Beaucoup de produits normaux, très peu d'exemples de défaut | Détection d'anomalies | Peut apprendre une référence normale ; exige tout de même une validation des alertes |

La livraison actuelle prend en charge la première ligne. Changer de tâche nécessite
d'adapter les sorties, l'annotation, l'API et les tests, pas simplement le nom du poids.

## 4. Annoter et séparer les données

Pour la détection, tracer une boîte autour de chaque instance de défaut ciblé, selon
un guide commun. Faire relire un échantillon par un second annotateur et résoudre les
désaccords. Ne pas transformer « produit conforme » en boîte englobant toute l'image
si l'objectif est seulement de localiser des défauts.

Une image négative peut avoir un fichier d'annotation vide : elle ne contient aucun
défaut ciblé, selon la revue humaine. Une absence d'annotation accidentelle est au
contraire une erreur. Distinguer ces deux situations avant l'entraînement.

Créer trois groupes : entraînement, validation et test final. Séparer **par pièce,
lot ou séquence de prise de vue**, avant les augmentations. Des photos presque
identiques d'une même pièce réparties entre entraînement et test fausseraient l'évaluation.
Les augmentations ne doivent pas fabriquer de situations physiquement impossibles.

Une répartition comme 70/15/15 est seulement un point de départ ; vérifier que chaque
classe est suffisamment représentée et que les lots de test reflètent le futur usage.
Le jeu de test reste fermé jusqu'à la fin du choix des réglages.

## 5. Organiser le format YOLO

Sous `dataset/`, créer les dossiers `images/train`, `images/val`, `images/test`, puis
`labels/train`, `labels/val`, `labels/test`. Une image `piece_001.jpg` correspond à
`piece_001.txt` dans la partition correspondante.

Chaque ligne d'annotation comporte : `class_id centre_x centre_y largeur hauteur`.
Les quatre coordonnées sont normalisées entre 0 et 1 par rapport à la taille de l'image.
Vérifier visuellement les annotations après export ; un format accepté par un logiciel
peut encore contenir des boîtes incorrectes.

Créer `dataset/data.yaml`. **Le gabarit suivant doit être complété, il n'est pas un jeu de données fourni :**

```yaml
path: C:/Users/VotreNom/Documents/PLASTIDAY_AI/dataset
train: images/train
val: images/val
test: images/test
names:
  0: NOM_EXACT_DE_LA_PREMIERE_CLASSE_VALIDEE
```

Ajouter autant d'identifiants consécutifs qu'il y a de classes réellement définies.
Utiliser des barres `/` dans ce chemin YAML simplifie l'utilisation sous Windows.

## 6. Entraîner, après vérification du dataset

Les commandes suivantes sont des instructions à exécuter **avec vos données**. Aucun
entraînement industriel n'a été lancé lors de cette livraison.

```powershell
yolo detect train model=yolov8n.pt data=dataset/data.yaml epochs=50 imgsz=640 device=cpu project=runs name=plastiday
```

Le modèle général sert de point de départ pour l'apprentissage par transfert. `epochs=50`
est un réglage initial, pas une garantie ni un optimum. Le CPU peut être lent ; un GPU
local compatible demanderait d'installer la bonne version CUDA de PyTorch et de choisir
le dispositif approprié. Aucun service distant n'est nécessaire pour cette procédure.

Ultralytics affiche le dossier réellement créé ; s'il existe déjà, le nom peut être
incrémenté. Utiliser le chemin annoncé, par exemple `runs/detect/...` ou le dossier
`runs/plastiday` selon la configuration effective. Ne devinez pas le chemin du poids :
retrouvez son sous-dossier `weights/best.pt` dans le journal d'entraînement.

## 7. Évaluer honnêtement

Après sélection du modèle et du seuil sur la validation, utiliser le jeu de test final :

```powershell
yolo detect val model="CHEMIN_REEL/weights/best.pt" data=dataset/data.yaml split=test imgsz=640 device=cpu
```

Remplacer `CHEMIN_REEL` avant exécution. Conserver les sorties réellement obtenues,
les tailles des partitions, les versions logicielles et les paramètres. Aucune valeur
de précision, rappel ou mAP n'est fournie ici pour des produits industriels.

- **Faux positif :** une zone correcte est signalée comme défaut ; risque d'alerte inutile.
- **Faux négatif :** un vrai défaut n'est pas signalé ; risque de laisser passer une pièce.
- **Précision :** part des détections retenues qui correspondent à des défauts annotés,
  pour une définition de correspondance et un seuil donnés.
- **Rappel :** part des défauts annotés effectivement retrouvés dans ces conditions.
- **IoU :** mesure du recouvrement entre deux boîtes ; sert à définir une correspondance.
- **mAP :** synthèse de précision/rappel selon les classes et seuils de recouvrement ;
  ce n'est pas un taux de conformité des produits.

Examiner les erreurs **par classe, lot, couleur, angle, taille du défaut et éclairage**.
Un score moyen peut cacher une classe rare mal détectée. Garder un échantillon indépendant
pour vérifier le fonctionnement sur des conditions nouvelles. Le responsable qualité
doit définir les erreurs acceptables et les contrôles humains nécessaires.

## 8. Charger les poids et configurer un signalement

Copier le fichier `best.pt` retenu dans `models/`, redémarrer, puis :

```powershell
python scripts/inspect_model.py
```

Copier l'empreinte affichée et les noms **exacts** des classes. Dans
`config/inspection_rules.json`, remplir :

| Champ | Valeur attendue |
|---|---|
| `enabled` | `true` seulement après une revue humaine documentée |
| `model_sha256` | Empreinte exacte du fichier inspecté |
| `defect_classes` | Liste JSON des noms réels de défauts à signaler |
| `minimum_confidence` | Seuil choisi avec les données de validation, entre 0,05 et 0,95 |
| `validation_reference` | Référence réelle du rapport/protocole justifiant cette règle |
| `rule_version` | Identifiant de version choisi et enregistré |

Redémarrer, vérifier `rule_active` dans `/api/health`, puis tester des exemples positifs
et négatifs connus. Le code vérifie l'empreinte et les classes ; il ne sait pas juger
la valeur scientifique de votre référence. Un champ rempli n'est pas une certification.

Si le seuil de l'interface est supérieur au seuil de la règle, des signaux peuvent
être filtrés avant son application. La réponse indique ce risque lorsqu'aucun défaut
ciblé n'est signalé. Maintenir le seuil opérateur au niveau validé pour une comparaison.

Le résultat reste un signal à examiner. Pour aller jusqu'à OK/NOK, il faudrait aussi
établir que le bon produit est présent, entièrement visible, avec la qualité d'image
requise et une couverture suffisante des contrôles ; cela dépasse les preuves disponibles.

Sources techniques : [format YOLO](https://docs.ultralytics.com/datasets/detect/),
[entraînement](https://docs.ultralytics.com/modes/train/),
[validation](https://docs.ultralytics.com/modes/val/).
