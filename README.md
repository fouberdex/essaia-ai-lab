# ESSAIA — AI Scientific Laboratory

Pr. Menaceur F. · Master Technologie Alimentaire · 2026/2027

Laboratoire complémentaire au cours Moodle 355. Les neuf TP existants sont adaptés pour l'exécution sans installation étudiante. Les données sont synthétiques. Les supports et quiz Moodle existants restent inchangés.

## 1. Publication GitHub Pages (enseignant uniquement)

1. Décompressez cette archive. Créez sur GitHub un dépôt **public** nommé `essaia-ai-lab` (initialisez avec un README si GitHub le propose). Ne publiez aucune donnée confidentielle ni corrigé de quiz.
2. À la racine du dépôt, choisissez **Add file → Upload files**. Déposez le contenu du dossier extrait : `index.html`, `assets/`, `data/`, `notebooks/`, `README.md`, `.nojekyll` et `Integration_Moodle.html`. Ne déposez pas le ZIP lui-même ni un dossier parent englobant tout.
3. **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: main → / (root) → Save.** Si GitHub Pages propose une URL, ouvrez-la. Le fichier `index.html` est l'accueil. La publication peut nécessiter une action de validation GitHub.
4. Testez le TP 00 : **Exécuter** ; vérifiez les statistiques et graphiques. Le premier lancement télécharge Python et les dépendances via jsDelivr (version Pyodide 0.27.7). Le temps dépend de la connexion et de l'appareil. Testez aussi TP 05 et 07. Aucun compte étudiant GitHub ni installation locale n'est nécessaire. Les calculs et modifications se font dans le navigateur. Ne collez pas de code non fiable ni de données confidentielles.
5. Testez **Scientific 3D** : les trois scènes disposent de paramètres recalculés. Plotly utilise WebGL lorsqu'il est disponible, sinon Canvas 3D. Les graphiques Python et 3D peuvent être exportés.

## 2. Google Colab

Chaque notebook `.ipynb` inclut le CSV exact encodé et les résultats d'une exécution Python native. Dans Colab, **File → Upload notebook** et sélectionnez le notebook. Puis **Runtime → Run all**. Les bibliothèques courantes sont normalement préinstallées ; si un import échoue, installez-le dans le runtime Colab (et non sur l'ordinateur). Sauvegardez une copie personnelle. Après publication dans un dépôt GitHub Pages standard `https://UTILISATEUR.github.io/essaia-ai-lab/`, les boutons Colab ouvrent automatiquement le notebook correspondant depuis la branche `main`. Les étudiants peuvent utiliser le laboratoire sans compte Google ; Colab demande généralement un compte Google pour exécuter.

## 3. Moodle — droits enseignant uniquement

Accédez au cours : https://moodle.essaia.dz/course/view.php?id=355 . Ne réimportez ni la sauvegarde MBZ ni la banque de questions. Utilisez les ressources existantes.

- Ouvrez `Integration_Moodle.html` (fichier local, ou publié sur Pages). Renseignez l'URL réelle GitHub Pages et l'identifiant du dépôt GitHub. La page génère les liens par séance.
- Dans chaque section Moodle : **Edit mode → Add an activity or resource → URL**. Nom : `TP XX — Python interactif`. Collez le lien du TP. **Save and return to course**. Vous pouvez choisir l'affichage en nouvelle fenêtre.
- Alternative immédiate : ajoutez le fichier `TP_XX.ipynb` comme ressource **File**, puis un lien URL vers `https://colab.research.google.com/`. Les étudiants téléchargent le notebook puis l'importent dans Colab. Cette alternative fonctionne avant la publication GitHub Pages.
- Pour collecter les travaux : **Add an activity or resource → Assignment**. Activez **File submissions** et demandez le notebook `.ipynb` ou le script `.py`, les figures et un commentaire. Note proposée : /20. Conservez les quiz autocorrigés déjà créés. Le site externe n'envoie pas automatiquement les notes à Moodle.

## Validation et limites

- Les 9 notebooks ont été exécutés de bout en bout avec Python natif/scikit-learn 1.8.0 et validés par nbformat. Le TP 07 peut atteindre max_iter : ne pas assimiler cela à une convergence garantie.
- Les 9 onglets, les interactions des trois scènes et le rendu Canvas 3D ont été testés dans Chromium avec les ressources locales injectées (navigation HTTP bloquée dans l'environnement de test). L'exécution de Pyodide dans un vrai site et l'exécution Colab distante ne sont pas validées ici. Testez ces étapes avant diffusion aux étudiants.
- Le navigateur charge les bibliothèques via Internet ; ce n'est pas un package hors ligne complet. Les versions de scikit-learn dans Pyodide et Colab peuvent différer. Le réseau neuronal est un MLP de démonstration ; le laboratoire ne prétend pas offrir une pile PyTorch/GPU avancée.
- Le contenu GitHub Pages est public ; ne publiez que les ressources diffusables. Aucun accès administrateur au serveur Moodle n'est requis. Aucun dépôt ni modification de Moodle n'a été réalisé à distance.

## Sources et dépendances

Scripts et consignes : kit pédagogique existant `ESSAIA_IA_Kit_import_Moodle.zip`, neuf archives TP et CSV de séchage. Adaptations : visualisations supplémentaires, intégration des données et interface web.
- Pyodide : https://pyodide.org/en/0.27.7/usage/webworker.html
- GitHub Pages : https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- Colab : https://colab.research.google.com/
- Plotly.js : https://plotly.com/javascript/ (bundle local, licence MIT conservée dans l'en-tête).
