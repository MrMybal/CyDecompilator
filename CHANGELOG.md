# Changements

[English](CHANGELOG.en.md) · [README de l’application](README.fr.md) · [Publications](https://github.com/MrMybal/CyDecompilator/releases)

CyDecompilator est **en développement**. Windows x64 est pris en charge ; Linux x64 est expérimental.
Les paquets Windows complets incluent leur runtime ; la petite mise à jour applicative demande un runtime compatible existant. Le numéro de version ne garantit ni reconstruction complète ni compatibilité console.

## 1.5.8 — 5 décembre 2026

- Mise à jour vers CyMCPSDK 0.8.0 avec découverte à la demande, catégories et schémas chargés sur sélection.
- Code Mode embarqué activé par défaut : chaînes d’API JavaScript dans l’application, sans Node.js ni processus auxiliaire.
- Index documentaire activé par défaut ; guide IA et manuel lisibles uniquement à la demande.
- Grep natif des résultats avec contexte, pagination et lecture du résultat conservé sans réexécution.
- Instrumentation CyInsight facultative, avec session partagée et confidentialité des captures vérifiée.
- Binaires Windows et Linux reconstruits localement. L’ABI du runtime évolue : utiliser les paquets complets pour la mise à jour.

## 1.5.7 — 2 décembre 2026

- Débogueur natif pour les exécutables Windows x64, accessible depuis l’investigation d’une fonction décompilée.
- Points d’arrêt et surveillance de la mémoire, avec valeurs avant et après écriture, registres et pile d’appels.
- Correspondances entre adresses d’exécution, fonctions, pseudo-code et types candidats issus de l’analyse statique. Le débogueur retrouve la même fonction malgré le déplacement de l’adresse de chargement.
- Commandes CLI et MCP pour démarrer, piloter et interroger une session de débogage.

## 1.5.6 — 29 novembre 2026

- Correction du démarrage Linux lorsque les polices d’interface attendues sont absentes : taille de référence explicite pour la police de secours avant fusion et détection des polices Roboto fournies dans leur sous-dossier.
- Conservation du nom CyDecompilator et du choix de destination dans les installateurs ; procédure bilingue de réinstallation avec sauvegarde des données.
- Paquets Windows/Linux et portables générés localement à partir des runtimes validés de la 1.5.5. Binaires natifs, ABI, identifiant et politique de confiance conservés ; correctif Python CyUI tracé par empreinte.

## 1.5.5 — 29 novembre 2026

- Adoption de CyInstaller 0.1.0 pour les mises à jour en mode GitHub avec vérification SHA-256.
- Manuel bilingue CyDoc 0.2.0 avec parcours guidés, recherche par section et schémas agrandissables.

## 1.5.4 — 20 novembre 2026

- Mise à jour de CyMCPSDK compilé localement vers la version 0.7.2, révision `e562c73`, compatible avec `34d4bca`.
- MCP local en Free par défaut : accès loopback par adresse seule à toutes les opérations exposées, sans confirmation supplémentaire ; validation des arguments maintenue.
- Conservation des choix explicites Local contrôlé, Jeton seul et Protégé ; migration des réglages sans profil vers Free. Ajout du sélecteur de profil et de la copie de l’adresse locale.
- Utilisation du serveur HTTP natif du SDK et sources locales figées avant compilation pour conserver une provenance reproductible.
- Documentation hors ligne anglais/français actualisée et reconstruction de l’installateur Windows, du portable et de la mise à jour applicative. L’ABI reste compatible avec la 1.5.3 ; depuis la 1.5.2, un paquet complet demeure nécessaire.

## 1.5.3 — 19 novembre 2026

- Remplacement de l’intégration de l’ancien SDK Python par CyMCPSDK 0.7.0 compilé, en conservant tâches durables, opérations métier et permissions.
- Pilotage par une IA externe via le CLI natif du SDK : choix automatique de l’instance ouverte ou du mode sans fenêtre, describe/invoke, JSONL persistant, consultation des tâches, résultats par morceaux, attente et annulation.
- Assistant intégré avec réponses progressives, conversations enregistrées, restauration, pièces jointes et outils MCP externes explicitement autorisés.
- Réglages indépendants de découverte compacte, cache, notifications, recherche native, quotas/dossier temporaire, mesures et projection du contexte API.
- Manuel CyDoc hors ligne anglais/français, guide CLI pour l’IA, README et notices actualisés.
- Installateur Windows x64, portable et archive applicative reconstruits.

### Mise à niveau et limites

Depuis la 1.5.2, utiliser l’installateur ou le portable complet : l’ABI du runtime natif a changé. Sauvegarder séparément `data/` avant de remplacer les fichiers applicatifs/runtime d’un portable existant. La petite archive exige le nouveau runtime compatible. Moteurs et chaînes de compilation optionnels restent séparés. Windows x64 est vérifié ; Linux reste expérimental. Claude Code a renvoyé AuthenticationRequired lors du contrôle du fournisseur natif ; le pilotage CLI externe n’exige pas de fournisseur intégré. L’écart d’empreinte préexistant des références Unreal reste non résolu.

## 1.5.2 — 7 novembre 2026

- Installateur Windows x64 et ZIP portable complets, avec Python 3.11.18 déplaçable, 37 dépendances figées par empreinte et le SDK CyToolsCore 0.10.1 identifié par ses sources.
- Installation anglais/français pour le compte courant, menu Démarrer et raccourci bureau optionnel. La désinstallation préserve les données et moteurs créés après installation.
- Lanceurs GUI/CLI natifs, proxy pour les anciens chemins Python et conservation des venv de développement existants.
- L’outil de mise à jour choisit la petite archive applicative même si les paquets complets apparaissent d’abord.
- README, guides intégrés d’installation/MCP anglais/français, provenance du runtime et notices actualisés.

### Disponibilité et limites

La [publication 1.5.2](https://github.com/MrMybal/CyDecompilator/releases/tag/v1.5.2) propose installateur, ZIP portable complet, mise à jour applicative seule et leurs fichiers SHA-256. Les moteurs et outils de compilation restent séparés. Les livrables Windows ne sont pas signés : aucun certificat de signature n’est configuré. Linux reste expérimental. Les limites de parcours de la version 1.5.1 ci-dessous restent applicables ; consulter le [suivi des problèmes](https://github.com/MrMybal/CyDecompilator/issues).

## 1.5.1 — 6 novembre 2026

- Documentation CyDoc mise à jour : manuel humain complet en anglais et français,
  navigation hiérarchique, recherche globale en haut et infobulles détaillées.
- Références publiques des opérations et des liens d’aide, avec paramètres, retours
  et exemples traduits ; consignes IA séparées dans `DocAI.md`.
- Nouveau dossier `app/Documentation/` autonome, utilisable hors ligne ; F1,
  aides contextuelles et anciens liens conservés.
- Génération et distribution du lecteur complet dans l’application et sur GitHub Pages.
  Sources et outils documentaires séparés dans `.CyDocBuild/`.

### Disponibilité et problèmes connus

La [publication 1.5.1](https://github.com/MrMybal/CyDecompilator/releases/tag/v1.5.1) contient le lanceur
Windows, l’application et le manuel hors ligne. Conserver les dossiers `runtime/` compatible et `data/`
existants. Les changements des sources ou de la documentation postérieurs au tag ne modifient pas cette archive.

La publication ne fournit pas de liste des bogues un par un. Consulter le véritable
[suivi des problèmes](https://github.com/MrMybal/CyDecompilator/issues) et
[la couverture des fonctions](app/Docs/CapabilityCoverage.md) ; l’absence de ticket mentionné ne prouve
pas qu’un parcours est exempt de bogues.

### Limites documentées

- Linux x64 est expérimental ; aucune publication Linux ou macOS prête à l’emploi n’est proposée ici.
- Python 3.9+ : pas de décompilation complète en sources ; bytecode et reconstruction IA disponibles.
- Les bibliothèques DXIL (`lib_6_x`, ray tracing) n’exposent actuellement que leur première fonction.
- Les archives PyInstaller chiffrées (`--key`) et les installateurs NSIS/Inno sont détectés mais pas extraits.
- La reconstruction des types C natifs reste limitée : les structures peuvent apparaître sous forme
  d’expressions pointeur/décalage. Les prototypes ARM64 placent les paramètres entiers avant les flottants.
- Les services C# demandent les références adaptées du SDK .NET. Le débogage natif et .NET Framework
  n’est pas disponible ; la console d’exécution/débogage ne permet ni saisie interactive ni modification des variables.
- La reconstruction et le remplacement de fonctions ont des contraintes de format, dépendances, ABI
  et signature. Une compilation réussie ne prouve pas l’équivalence du comportement.
- Les conversions PS5/Xbox restent expérimentales et dépendent de backends séparés et du jeu.
  La Xbox d’origine permet seulement l’inspection/préparation. Une conversion ne garantit ni jouabilité ni 60 FPS.
- L’analyse des gros binaires par Ghidra peut être longue ; la limite de fonctions est réglable dans Moteurs.

Il s’agit de limites du périmètre, pas de tickets de bogue confirmés inventés. Consulter
[le manuel](https://mrmybal.github.io/CyDecompilator/manual/Documentation.html#/fr/start) pour chaque parcours.

## 1.5.0 — 2 novembre 2026

- Migration vers CyUI 1.2 modulaire : vues de code, édition JSON, différences Git et
  refactorisations, journaux filtrables, diagnostics, Markdown et conversations IA.
- Palette de commandes Ctrl+Maj+P, propriétés de fonctions filtrables et captures
  graphiques avec zoom, déplacement et ajustement à la fenêtre.
- Révision CyUI épinglée, empreintes des sources et lien vers la licence MIT, dont
  une copie est incluse pour rester consultable sans accès au dépôt privé.
- Préparation et conversion PS5 via AnyPS5/UltraPack optionnels, diagnostic relié aux
  fonctions et profils graphiques natifs expérimentaux. Compatibilité des jeux et
  objectif de 60 FPS toujours non établis.
- Règles et profils de reconstruction Unreal exposés au Runtime, à MCP et à l'agent ;
  la conversion des jeux reste distincte.
- Conservation de l'éditeur natif pour la complétion, le débogage et Undo/Redo.
- Lanceur Windows recompilé ; runtime privé et moteurs à conserver séparément.

## 1.4.0 — 17 octobre 2026

- Interface CyUI : navigation latérale, cinq thèmes, densité et taille du texte réglables,
  barres d’outils avec infobulles et dispositions adaptées aux petites fenêtres.
- Assistant organisé en parcours autonome, conversation et actions sur une fonction.
- Agent autonome accessible dans l’application et par MCP, avec reprise, sauvegardes Git,
  corrections, compilation et preuves de validation avant de terminer une reconstruction.
- Catalogue MCP complet, guide de connexion et skill CyDecompilator installable.
- Conservation du chemin de l’application originale lors de la préparation des entrées,
  et protection des sources ouvertes pendant les modifications autonomes.
- Lanceur Windows recompilé et inclus dans l’archive d’application ; runtime privé et
  moteurs conservés dans l’installation existante.
