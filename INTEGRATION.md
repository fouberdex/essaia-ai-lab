# Intégration ESSAIA AI Lab

## Architecture et sources

GitHub conserve le manuel, les notebooks étudiants et les données synthétiques. GitHub Pages est publié depuis `main`, à la racine. Le site construit les liens Colab à partir du dépôt, de la branche de publication et du chemin du notebook. Le fichier est ouvert depuis GitHub, puis l’étudiant enregistre sa copie privée dans son propre Drive.

Moodle 355 conserve les PDF, les consignes officielles, les devoirs et les notes. Le site renvoie directement aux ressources Moodle, avec la connexion institutionnelle requise. Le [guide étudiant Moodle](https://moodle.essaia.dz/mod/page/view.php?id=6836) est dans les informations générales. Le [guide étudiant du site](guide-etudiant.html) contient le même parcours. Le dossier Drive enseignant contient des index privés qui pointent vers ces sources. Les fichiers de référence restent versionnés dans GitHub.

## Inventaire initial et rapprochement

- Le dépôt était propre sur `main` à `5ef2c92`. Le dépôt est public, `main` était l’unique branche distante et l’API Pages confirmait la publication depuis `main:/`. Aucun workflow GitHub Actions initial.
- Le manuel actif contenait dix chapitres et dix notebooks intégrés dans son HTML. Son bouton Colab pointait sur l’accueil générique et le téléchargement lisait le contenu encodé. L’ancien `assets/app.js`, détaché du manuel actif, et l’ancien générateur Moodle reposaient sur neuf TP et sur une résolution séparée des chemins.
- Les neuf fichiers GitHub historiques sont `TP_00`, `TP_01`, `TP_02A`, `TP_02B`, `TP_03` à `TP_07`. Le manifeste conserve l’inventaire et les anciennes routes des neuf TP. `TP_02B` reste un complément historique sur K-means et PCA rattaché à C06. Les chemins historiques restent accessibles.
- Les dix TP `TP_01` à `TP_10` du kit Moodle local ont été vérifiés avec l’autre copie locale du manuel V2. Leurs fichiers correspondent aux dix chapitres nommés dans les consignes Moodle. Ils sont publiables dans `notebooks/cours/` pour éviter les collisions de noms. Deux CSV du kit sont utilisés sous `data/cours/`, et les deux CSV historiques restent sous `data/`. Le jeu synthétique de C03 contient 240 lignes et 60 lots. Les PDF et ZIP Moodle sont répertoriés par activité et restent sur Moodle.
- Avant intervention, le cours contenait dix sections pédagogiques en ordre C01 à C10 avec objectifs, PDF, consignes, ZIP, forums et pages d’aide. L’index enseignant contenait zéro activité de type Devoir. Les sections administratives et de fin de cours sont hors de la série C01–C10.
- La recherche Drive authentifiée sur le nom du cours, les noms de TP, les CSV et l’extension ipynb n’a pas retrouvé d’anciens masters du cours. Le dossier de projet et cinq index ont été créés sans partage supplémentaire. Aucun doublon confirmé n’a été déplacé. Le dossier Archives est prévu pour les versions de test et les anciens fichiers dont la provenance aura été vérifiée.

## Manifeste et maintenance

[assets/course-manifest.json](assets/course-manifest.json) donne le dépôt et sa branche publiée, le cours Moodle, le guide et les chapitres dans l’ordre du manuel. Chaque chapitre porte son identifiant, titre, objectif, chemin et version du notebook, liste de CSV, identifiants de section et d’activités Moodle, état de visibilité du devoir et livrables. Les identifiants Moodle sont les identifiants de modules du cours visibles dans les URL. Les données et notebooks historiques ont leur propre inventaire.

1. Pour ajouter un chapitre, reprenez l’identifiant du plan pédagogique et ajoutez l’entrée au manifeste et à `BOOK.chapters` dans `index.html`, dans le même ordre. Ajoutez le notebook dans `notebooks/cours/`, les fichiers nécessaires et les identifiants Moodle dès qu’ils sont vérifiés.
2. Pour modifier un notebook, conservez son chemin lorsqu’il est déjà publié. Actualisez la version du manifeste et de la métadonnée `essaia`, le titre et les objectifs si nécessaire, puis testez son exemple en noyau CPU neuf. Laissez les exercices à compléter par les étudiants. Nettoyez les sorties avant le commit.
3. Pour changer un CSV, vérifiez la provenance, les colonnes, l’encodage UTF-8 et les unités. Actualisez son chemin dans le manifeste si nécessaire. La commande `--sync` reconstruit les cellules générées d’après le CSV et les identifiants de remise. Un changement de CSV se vérifie par réexécution des notebooks concernés.
4. Utilisez [la page de réconciliation](Integration_Moodle.html) pour relire les liens de la version autorisée. Dans Moodle, réutilisez les sections, pages et modules identifiés. Les dix pages d’aide (`help_id`) et les dix pages de consignes (`instructions_id`) ouvrent directement les notebooks de la branche publique `integration-essaia-learning`. Conservez cette branche pendant que Moodle l’utilise. GitHub Pages utilise les mêmes dix notebooks depuis `main` (commit `a09dbd3`). Si Moodle doit ensuite utiliser cette branche, actualisez et vérifiez les vingt liens ensemble. Conservez les ZIP existants pour le repli pendant la transition et comparez leurs versions avant toute mise à jour.
5. Dans Drive, un document d’index contient des liens vers GitHub et Moodle. Gardez les références aux masters sur la branche publiée et déplacez les éventuelles copies périmées dans Archives après vérification des parents et des autorisations. Donnez au compte ou groupe institutionnel le rôle de lecteur si un partage s’avère nécessaire. Les corrections et ressources enseignant vont dans un dossier privé. L’accès anonyme nécessaire aux travaux se limite au dépôt public et à GitHub Pages.

## Validation et ouverture des devoirs

```sh
python -m pip install -r scripts/requirements.txt
python scripts/validate_course.py --sync
python scripts/validate_course.py --require-moodle --execute
node scripts/check_course_links.cjs
python -m http.server 8765
```

Le contrôle GitHub Actions s’exécute sur la branche et sur les futures demandes de fusion. Il couvre le schéma des notebooks, les chemins, la casse, les jeux de données intégrés, les versions et titres, les mappings Moodle, les liens locaux, des motifs courants de secrets, et l’exécution CPU. `--require-moodle` exige des identifiants de devoir. La présence d’un identifiant et la forme d’une URL sont des preuves structurelles. Vérifiez la visibilité, les fichiers admis et le carnet de notes dans Moodle avec une session autorisée. Vérifiez le titre de la première cellule et le nom du fichier dans Colab. Un retour HTTP valide ne prouve pas le chargement du notebook.

Les devoirs 6826 à 6835 ont été créés en mode masqué, avec dépôt de fichiers activé, dates désactivées et maximum de 20 points repris des critères proposés dans les consignes. Les étudiants voient le guide et les chapitres. Moodle a renvoyé `Unknown file types: .ipynb` lorsque le champ a été renseigné explicitement. Les dix activités masquées autorisent actuellement les fichiers sans filtre. Demandez à un administrateur Moodle de confirmer ou d’enregistrer l’extension auprès de l’établissement. Reconfigurez ensuite les formats `.ipynb` dans chaque devoir, avec `.csv` pour C03. Avant d’ouvrir les activités, vérifiez la catégorie de notation et l’effet sur le total, les droits de remise et les formats en aperçu étudiant ou dans un environnement de test. Renseignez alors `assignment_visibility` dans le manifeste et resynchronisez les notebooks. Aucune soumission fictive n’est nécessaire sur les activités réelles.

## Retour arrière

Le point de départ Git est `5ef2c92`. La branche de revue peut être abandonnée ou corrigée par un nouveau commit. Si une régression est découverte après une publication autorisée, rétablissez le commit Git précédent via un revert et utilisez les ZIP déjà présents dans Moodle pendant le rétablissement. Pour Moodle, gardez ou remettez les nouveaux devoirs en mode masqué et rétablissez le texte précédent à partir des pages de consignes ou de la sauvegarde ciblée. Conservez les identifiants des devoirs et les éventuels travaux déjà déposés. Dans Drive, déplacez les seuls éléments concernés vers leur parent précédent ou Archives en conservant les liens et contrôlez à nouveau leurs permissions.

Voir la [matrice de validation](VALIDATION.md) pour les contrôles réalisés et leurs limites.
