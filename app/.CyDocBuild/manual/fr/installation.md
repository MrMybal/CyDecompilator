---
id: installation
title: Installation et premier lancement
description: Conserver une installation complète et vérifier les prérequis de chaque tâche.
section: Bien démarrer
parent: start
order: 1
sourceRevision: 6
previous: start
next: engines#pick-an-engine
---

## Conserver l’installation complète {#keep-the-complete-installation-together}

Windows x64 propose deux paquets complets, comprenant Python et les bibliothèques nécessaires. Aucun Python système n’est requis.

- **Installateur :** exécutez le fichier EXE de configuration, choisissez sa langue et sa destination, puis lancez depuis le menu Démarrer. L’emplacement par défaut est accessible au compte courant sans droits administrateur. Le raccourci sur le bureau est optionnel.
- **ZIP portable** — Extrayez toute l’archive dans un dossier accessible en écriture, puis lancez **CyDecompilator.exe**. Conservez **app/**, **runtime/** et **_cyinstall/** à côté de l’exécutable.
- **Mises à jour** — Utilisez [Rechercher des mises à jour](doc:settings#configuration-and-updates) depuis l’installation ou la copie portable. Pour quitter l’ancien updater, commencez par installer un paquet complet.

Linux x64 reste expérimental et utilise **CyDecompilator.sh** avec un runtime créé sous Linux. Les paquets Windows ne fonctionnent pas sous Linux. Les moteurs d’analyse et chaînes de compilation optionnels s’installent séparément depuis la page Moteurs.

| Dossier | Rôle |
|---|---|
| app/ | Code, traductions, manuel intégré et notices |
| runtime/python/ | Interpréteur privé et dépendances Python installées |
| runtime/engines/ | Moteurs d’analyse et chaînes d’outils optionnels |
| data/ | Projets, réglages, historique, tâches et rapports |

Ne déplacez pas un environnement virtuel Python en supposant qu’il fonctionnera encore : ses lanceurs peuvent contenir des chemins absolus. Pour une installation de développement neuve, créez-le à son emplacement définitif, puis installez les dépendances de l’application et compilez le SDK natif CyMCPSDK depuis ses sources locales ou fournies. La procédure développeur figure dans **app/README.md**. L’exécution Linux et chaque moteur ont leurs propres limites de validation ; les résultats Windows ne prouvent pas la compatibilité Linux.

## Choisir le dossier d’installation {#choose-the-installation-folder}

Le setup Windows propose **%LOCALAPPDATA%/Programs/CyDecompilator** pour le compte courant. Le **.run** Linux propose **~/.local/opt/CyDecompilator**. Les deux permettent de choisir une autre destination, sous réserve de ses permissions. Le dossier final porte le nom **CyDecompilator** ; adopter CyInstaller n’ajoute pas de suffixe d’installateur. Les raccourcis et l’entrée de désinstallation conservent le nom de l’application. Le **.deb** Linux utilise l’emplacement géré par le paquet, **/opt/cy.tool.decompilator** ; choisissez le **.run** ou un ZIP portable pour un emplacement personnalisé.

Le setup refuse une cible non vide sans installation gérée reconnue avant tout nettoyage ancien. Si un autre installateur possède la destination, fermez ses processus, sauvegardez ses données hors des deux dossiers de programme, lancez son désinstalleur enregistré en conservant les données, puis vérifiez que la cible est disponible avant de lancer le setup. Conservez la sauvegarde jusqu’à validation de la nouvelle installation et des données restaurées.

## Changer le dossier d’installation {#change-the-installation-folder}

Une valeur par défaut corrigée concerne seulement les nouvelles installations. Une copie déjà gérée, y compris dans un dossier suffixé, continue de se mettre à jour à son emplacement enregistré. Ne renommez pas son dossier installé et ne modifiez pas ses reçus ou chemins de registre.

Pour changer l’emplacement d’une installation :

1. Fermez CyDecompilator et son updater. Sauvegardez **data/**, **runtime/engines/**, **runtime/downloads/** et les autres fichiers créés par l’utilisateur hors des racines ancienne et nouvelle. Gardez les projets externes à leurs emplacements habituels. Vérifiez que la sauvegarde est lisible.
2. Lancez le désinstalleur enregistré de cette copie, en conservant configuration et données. Ne supprimez pas manuellement une destination occupée ni les données conservées.
3. Lancez le setup complet de confiance, avec la même identité applicative, la même politique de confiance et le même périmètre personnel. Choisissez une destination normale ou personnalisée disponible.
4. Avant le premier lancement, copiez les données applicatives et moteurs sauvegardés dans leurs dossiers correspondants. Résolvez explicitement les conflits éventuels. Restaurez uniquement fichiers et données applicatifs ; laissez le setup créer **_cyinstall/** et ses enregistrements système.
5. Lancez CyDecompilator, vérifiez projets, préférences et moteurs, puis ouvrez sa fenêtre de mise à jour. Conservez la sauvegarde jusqu’à la réussite de ces vérifications.

Pour une copie portable, fermez-la et déplacez le dossier complet avec **_cyinstall/**, **data/** et son runtime. Ce déplacement portable pris en charge est distinct de la réinstallation en mode installé.

## Vérifier les prérequis selon l’objectif {#check-prerequisites-by-task}

1. Ouvrez [Moteurs](doc:engines). Installez uniquement les outils nécessaires au format ciblé, ou sélectionnez un outil compatible déjà présent.
2. Pour compiler des sources natives, installez la chaîne C/C++ adaptée. Les projets PE Windows utilisent généralement la charge de travail C++ de Visual Studio et le SDK Windows.
3. Pour les projets managés, fournissez un SDK .NET compatible et les références du framework ciblé. Java nécessite l’installation appropriée ; JavaScript/Electron nécessite Node.js et les composants optionnels sélectionnés.
4. Git est nécessaire pour l’historique et les sauvegardes des corrections automatiques.
5. Configurez un [fournisseur IA](doc:ai) uniquement si vous souhaitez cette assistance. La décompilation manuelle n’en nécessite pas.

## Confirmer l’installation {#confirm-the-installation}

Ouvrez **Options**, choisissez une langue et un thème, puis appuyez sur F1. Le manuel doit s’ouvrir même sans projet. Commencez par une petite entrée connue avant une application volumineuse. Un moteur installé et une analyse réussie sont deux états distincts : examinez le résultat de la tâche si le composant existe mais ne produit aucune fonction.

## En cas d’échec au lancement {#when-launch-fails}

Une erreur de runtime manquant signifie que le lanceur ne trouve pas son interpréteur privé. Réextrayez le paquet portable complet ou réinstallez. Les paquets complets utilisent **runtime/python/pythonw.exe** ; les venv de développement existants utilisent **runtime/python/Scripts/pythonw.exe**. Si une bibliothèque native ou un import Python échoue, consultez le **journal de l’application** et les dépendances du runtime correspondant, plutôt que d’installer des paquets dans un autre Python système. Consultez le [dépannage](doc:troubleshooting) et le [stockage](doc:storage) avant toute suppression.


L’application portable conserve ses données dans **data/** à côté d’elle. La désinstallation d’une copie installée préserve les projets, réglages et moteurs créés après installation. Sauvegardez-les avant toute suppression manuelle du dossier restant.
