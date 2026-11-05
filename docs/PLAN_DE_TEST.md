# Plan de test reproductible

## Préparation

Installer les dépendances de développement et démarrer le serveur selon le README.
Noter Python, système, versions, modèle, SHA-256 et seuil. Ne pas confondre la version
du logiciel, celle des poids et celle du dataset. Les résultats effectivement observés
figurent dans `RESULTATS_TESTS.md` ; les étapes suivantes servent à reproduire le protocole.

| Cas | Procédure | Comportement attendu | Type de preuve |
|---|---|---|---|
| 1. Image valide | Importer un JPG, PNG puis WEBP fixe | Aperçu, réponse 200, dimensions et image annotée | Test logiciel ; inférence réelle seulement avec vrais poids |
| 2. Image corrompue | Envoyer des octets non image avec le nom `test.jpg` via `/docs` | 400, erreur lisible, aucune détection de remplacement | Test logiciel |
| 3. Format non pris en charge | Envoyer un GIF renommé `.jpg` | 415 fondé sur le contenu réel | Test logiciel |
| 4. Fichier trop volumineux | Envoyer plus de 12 Mio | 413, y compris sans en-tête Content-Length | Test logiciel |
| 5. Aucun modèle | Dans une copie de test, ne placer aucun `.pt` ; démarrer | Page et santé disponibles, `model_loaded=false`, analyse 503 | Test logiciel |
| 6. Poids incompatibles | Dans une copie de test, fournir un poids corrompu ou une autre tâche | Diagnostic, repli général explicite s'il est possible | Test logiciel ; ne pas endommager l'original |
| 7. Objets présents | Modèle général + image d'exemple Ultralytics, seuil 0,45 | Boîtes et classes effectivement produites | Essai réel de détection générale |
| 8. Aucune détection | Image blanche, seuil 0,95 | Liste vide si le modèle ne détecte rien ; jamais OK | Essai réel et règle logicielle |
| 9. Serveur inaccessible | Fermer le serveur, actualiser son état puis tenter une action | Message de connexion, bouton désactivé, pas de succès simulé | Test d'interface |
| 10. Modèle industriel | Ajouter poids et exemples annotés vérifiés | Classes exactes, comparaison aux annotations, revue des erreurs | Validation industrielle, non réalisée faute de données |
| 11. Orientation | Utiliser un JPEG avec orientation EXIF | Dimensions corrigées, boîtes alignées | Test logiciel |
| 12. Transparence et animation | PNG transparent puis WEBP animé | Fond blanc pour le PNG ; refus de l'animation | Test logiciel |
| 13. Seuil et remplacement | Modifier le seuil, puis remplacer/retirer l'image | Résultat ancien effacé, nouvelle analyse nécessaire | Test d'interface |
| 14. Inférence en erreur | Test automatisé avec détecteur levant une exception | 500 explicite ; détails internes réservés au terminal | Test logiciel avec double |
| 15. Deux analyses simultanées | Test du verrou du modèle | Deuxième calcul refusé en 429 | Test logiciel |
| 16. Règle personnalisée | Tests avec classes/empreintes correspondantes puis divergentes | Signal uniquement si correspondance ; règle invalide désactivée | Test logique avec doubles, pas validation des défauts |

## Commandes

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
$env:PLASTIDAY_REAL_TESTS = "1"
python -m pytest -q -m integration
Remove-Item Env:PLASTIDAY_REAL_TESTS
```

Les tests avec doubles utilisent de petites images créées en mémoire et des sorties
synthétiques explicitement identifiées dans `tests/conftest.py`. Aucun de ces scores
ne constitue un résultat industriel. Les deux essais d'intégration utilisent vraiment
YOLOv8n. Ils restent ignorés par défaut pour éviter un téléchargement implicite ou un
usage involontaire d'un modèle personnalisé.

## Revue de l'interface

Tester à 1440 px, 820 px et 390 px de largeur. Vérifier la lisibilité, l'absence de
débordement horizontal de la page, le clavier, la fermeture du guide avec Échap et
les erreurs. Vérifier l'affichage d'une image choisie par fichier et par dépôt. En cours
de calcul, le bouton d'analyse et le remplacement doivent être désactivés. Après une
erreur, l'export d'un ancien résultat ne doit pas rester disponible.

## Fiche de validation industrielle à compléter

Pour chaque image indépendante : identifiant, lot, référence produit, conditions de
prise de vue, vérité terrain validée, prédiction, correspondance des boîtes, type
d'erreur, gravité et commentaire. Conserver les faux positifs et faux négatifs ; ne
sélectionner que les « belles » démonstrations cacherait les limites.

Prévoir aussi des images sans produit, un mauvais produit, un cadrage incomplet, un
fond inhabituel et des défauts rares. Faire valider le protocole et les critères
d'acceptation par l'encadrant et le responsable métier avant de publier des performances.
