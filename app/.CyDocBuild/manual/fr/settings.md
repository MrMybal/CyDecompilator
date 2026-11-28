---
id: settings
title: Préférences, mises à jour et licences
description: Régler l’apparence, les langues, les fournisseurs, les mises à jour et les licences.
section: Réglages et repères
order: 18
sourceRevision: 3
---

Ouvrez [Options](doc:settings) pour régler l’interface. Langue, thème, densité et taille du texte sont des préférences locales. Les changer ne modifie ni résultats d’analyse ni sources des projets.

## Langue et apparence {#language-and-appearance}

L’interface démarre en anglais et propose anglais, français, allemand, espagnol, italien, portugais, russe, chinois simplifié, japonais et coréen. Le choix s’applique sans redémarrage. Le manuel intégré existe intégralement en anglais et français ; son sélecteur peut remplacer le choix de l’interface. Les autres langues utilisent le manuel anglais.

Les thèmes sont Mid grey, Light grey, Amber night, Violet et Navy. Densité et échelle du texte modifient la disposition ; les fenêtres étroites déplacent certains panneaux en onglets. Réinitialiser l’interface ne supprime ni modèles, ni sources, ni réglages du fournisseur, ni analyses. Dans une image agrandie du manuel : molette pour zoomer, glisser pour déplacer et double-clic pour ajuster.

## Configurations et mises à jour {#configuration-and-updates}

Les configurations de génération enregistrent les paramètres pris en charge, pas les secrets d’authentification. Vérifiez une configuration avant de l’appliquer à un autre projet. Les réglages de stockage distinguent installation locale et caches partagés optionnels.

Dans une installation ou une copie portable gérée par CyInstaller, **Rechercher des mises à jour** ouvre la fenêtre de mise à jour de cette copie. Consultez les notes de version et enregistrez votre travail avant d’accepter. Le moteur télécharge le paquet par HTTPS depuis le dépôt GitHub configuré et vérifie son empreinte SHA-256. Les téléchargements de moteurs et les réglages IA se gèrent séparément.

Pour passer d’une ancienne installation à CyInstaller, utilisez l’installateur complet ou extrayez la nouvelle archive portable dans son propre dossier. Pour migrer une copie portable, fermez les deux copies puis transférez **data/** dans la nouvelle pour conserver projets et réglages.

## Notices de licence {#license-notices}

La section Licences d’Options présente application, moteurs et dépendances déclarés avec leurs notices originales disponibles. La notice MIT de CyUI est incluse localement même si son dépôt est privé. Un lien soumis à accès GitHub n’empêche pas de lire la copie incluse. Les libellés traduits ne constituent pas une traduction des textes juridiques, et la licence d’une dépendance ne remplace pas celle de l’application.

Pour une bibliothèque absente, une mise à jour incompatible ou un réglage défectueux, consultez l’[installation](doc:installation), le [stockage](doc:storage) et le [dépannage](doc:troubleshooting).
