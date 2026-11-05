# Résultats réellement exécutés

Date de préparation : **12 octobre 2026**. Environnement d'exécution : Linux x86_64,
Python 3.12.14, CPU. Les versions installées figurent dans `ENVIRONNEMENT_TESTE.txt`.
L'application, les tests et les inférences ont été exécutés ; il ne s'agit pas de
résultats projetés. **Aucune installation Windows ni validation industrielle n'a été exécutée.**

## Vérifications logicielles et inférences

| Vérification | Résultat constaté | Périmètre |
|---|---|---|
| Import de l'application Python | Réussi | Chargement du code et des routes |
| Syntaxe JavaScript (`node --check`) | Réussie | Analyse syntaxique du frontend |
| Tests logiciels pytest, hors intégration | **36 réussis** | Uploads, formats, corruption, limites, erreurs, verrou, règles et contrat JSON |
| Essais pytest avec vrais poids | **2 réussis** | Objets généraux sur `bus.jpg` et image blanche sans détection au seuil 0,95 |
| Cohérence des dépendances (`pip check`) | Aucune dépendance cassée signalée | Environnement Linux installé |
| Parcours navigateur automatisé | **9 groupes de vérifications réussis** | Vrai serveur, vraie inférence, interface et arrêt du serveur |

Les logs bruts sont dans `preuves/`. Les tests pytest ont émis un avertissement de
dépréciation de Starlette concernant son client de test `httpx` ; il n'a pas empêché
les tests de passer. Cet avertissement ne concerne pas une prédiction du modèle.

## Modèle général effectivement utilisé

- Fichier : `yolov8n.pt`, téléchargé depuis le dépôt officiel Ultralytics.
- Tâche vérifiée : `detect`.
- Classes lues : **80** classes générales.
- SHA-256 : `f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36`.
- Modèle industriel fourni par l'utilisateur : **aucun**.

La photo `bus.jpg` provient des fichiers d'exemple du paquet Ultralytics installé.
Elle sert uniquement à vérifier une détection générale. Elle ne représente pas
PLASTIDAY, ses produits, ses employés ou son site industriel.

Au cours du parcours navigateur, le modèle a retourné **4 détections** au seuil 0,45 :
une instance de `bus` et trois de `person`. Le détail exact des scores, boîtes, poids,
date et temps mesuré figure dans `preuves/inference_reelle.json`. Ces résultats
sont ceux de cette image et de cette exécution ; ils ne sont pas utilisés comme
valeurs par défaut dans l'application.

L'image blanche générée pour le second essai n'a donné aucune détection au seuil 0,95.
Le verdict est resté `unavailable` dans les deux cas. Ce test prouve la gestion d'une
sortie vide ; il ne démontre pas l'absence de défaut sur une pièce réelle.

## Vérifications du navigateur

Chromium Headless Shell **134.0.6998.35** sous Linux, piloté par Playwright.

1. Accueil avec état réel du modèle, analyse désactivée tant qu'aucune image n'est choisie.
2. Sélection d'image, indicateur de chargement, calcul réel et correspondance entre JSON et lignes affichées.
3. Export JSON téléchargé et relu ; bascule entre originale et détections.
4. Tablette à 820 px et mobile à 390 px : pas de débordement horizontal de la page.
5. Changement de seuil : résultat antérieur effacé, export désactivé jusqu'à une nouvelle analyse.
6. Retrait d'image et refus d'un fichier corrompu dans le navigateur.
7. Dépôt d'un fichier par événement de glisser-déposer.
8. Ouverture du guide et fermeture avec la touche Échap.
9. Arrêt réel du serveur : statut inaccessible et bouton d'analyse désactivé.

Aucune erreur JavaScript non interceptée ni requête HTTP vers un domaine externe n'a
été observée pendant ce parcours de l'interface. Cette observation est limitée au
scénario testé ; la page `/docs` utilise séparément les ressources Swagger habituelles.

Les captures dans `captures/` ont été produites pendant ces essais puis examinées.
La table peut défiler horizontalement sur mobile pour conserver les coordonnées de boîtes.
Le parcours ne constitue pas un audit complet d'accessibilité ni une validation de tous
les navigateurs mobiles.

## Ce qui n'a pas été testé

- Installation et exécution sur un ordinateur Windows physique.
- Safari/iOS, Firefox, Edge natif Windows et appareils mobiles physiques.
- Qualité de détection sur des bouteilles ou composants industriels de PLASTIDAY.
- Modèle personnalisé réel : aucun poids ni classe industrielle vérifiable n'a été fourni.
- Entraînement, annotation réelle et performances sur un jeu industriel indépendant.
- Caméra, GPU, usage multiutilisateur et exploitation en usine.

Les tests de classes personnalisées et de règles utilisent des **doubles réservés aux
tests**. Ils vérifient la logique du logiciel ; ils ne certifient aucun détecteur de
défauts. Aucune précision, aucun rappel, aucune mAP industrielle et aucun taux de rejet
ne peuvent être déduits du nombre de tests réussis.

## Reproduction du contrôle navigateur, facultative

Le fonctionnement de l'application ne nécessite pas Node.js. Pour répéter les tests
d'interface, installer Node.js puis, dans le projet :

```powershell
npm install --no-save playwright
npx playwright install chromium
$env:PLASTIDAY_PYTHON = (Resolve-Path ".\.venv\Scripts\python.exe").Path
$env:PLASTIDAY_TEST_IMAGE = (Resolve-Path ".\.venv\Lib\site-packages\ultralytics\assets\bus.jpg").Path
node tests/ui_check.cjs
Remove-Item Env:PLASTIDAY_PYTHON
Remove-Item Env:PLASTIDAY_TEST_IMAGE
```

Arrêter auparavant tout serveur sur le port 8000. Le script démarre et arrête son
propre serveur. Utiliser un environnement avec `yolov8n.pt` et sans `models/best.pt` :
ce scénario vise la démonstration générale. Les sorties vont dans `test-results/`.
Dans l'environnement de préparation, un exécutable Chromium disponible a été fourni
via `PLASTIDAY_CHROMIUM` ; cela ne fait pas partie de l'installation de l'application.
