---
id: start
title: Bienvenue dans CyDecompilator
description: Choisir un parcours, examiner une première entrée et parcourir ce manuel.
section: Bien démarrer
order: 0
sourceRevision: 3
previous:
next: installation
---

CyDecompilator inspecte des applications compilées, récupère du code et aide à créer, modifier et tester les projets sources pris en charge. Ce manuel est inclus dans l’application : sa consultation ne nécessite ni Internet, ni moteur d’analyse installé, ni compte IA, ni projet ouvert.

## Se repérer {#find-your-way}

- Ouvrez **Documentation** depuis la barre latérale ou la palette **Ctrl+Maj+P**. **F1** ouvre le guide de la page active.
- Cherchez un terme avec **Ctrl+K** ou le champ en haut du lecteur. Les résultats peuvent mener directement à une section. Utilisez le fil d’Ariane ou le sommaire pour vous repérer, et le **Mode lecture** pour masquer l’arbre sur ordinateur.
- Utilisez **Mon espace** pour retrouver les favoris et les notes de ce navigateur. Le sélecteur propose les éditions complètes en anglais et en français.
- Agrandissez une capture ou un schéma dans le lecteur, puis fermez la vue avec **Échap**. Les schémas proposent aussi une description textuelle.

## Obtenir un premier résultat {#first-useful-result}

Objectif : afficher le code récupéré et les instructions d’un même fichier. Après l’[installation](doc:installation), choisissez un petit fichier dont vous connaissez le format. Le shader DXBC de la capture utilise le moteur intégré.

```steps
{"items":[{"title":"Ouvrir un fichier","body":"Dans l’[espace de travail](doc:workspace#open-and-analyze), ouvrez le fichier avec **Ctrl+O** ou collez son chemin.","result":"Le format et l’architecture détectés s’affichent."},{"title":"Lancer l’analyse","body":"Choisissez le [moteur adapté](doc:engines#pick-an-engine) et attendez la fin de la tâche.","result":"Pour un fichier pris en charge, la liste des fonctions se remplit.","troubleshooting":"Consultez le [diagnostic par symptôme](doc:troubleshooting#locate-the-failure)."},{"title":"Examiner une fonction","body":"Sélectionnez une fonction et comparez les onglets de code récupéré et de désassemblage.","result":"Vous pouvez relier les instructions au code affiché et noter ce qui reste incertain."}]}
```

```diagram
{"type":"flow","title":"De l’entrée à la compréhension","description":"Une analyse commence par la conservation de l’entrée et se termine par des conclusions et des questions ouvertes.","nodes":[{"id":"step-0","label":"1. Conserver l’entrée","x":20,"y":20,"width":320},{"id":"step-1","label":"2. Examiner le format","x":370,"y":20,"width":320},{"id":"step-2","label":"3. Choisir un moteur","x":720,"y":20,"width":320},{"id":"step-3","label":"4. Analyser","x":720,"y":135,"width":320},{"id":"step-4","label":"5. Examiner le code","x":370,"y":135,"width":320},{"id":"step-5","label":"6. Conserver les conclusions","x":20,"y":135,"width":320}],"edges":[{"from":"step-0","to":"step-1"},{"from":"step-1","to":"step-2"},{"from":"step-2","to":"step-3"},{"from":"step-3","to":"step-4"},{"from":"step-4","to":"step-5"}]}
```




```image
{"id": "workspace-screenshot", "src": "assets/workspace.png", "alt": "Espace de travail affichant le shader de sommets DXBC fourni, décompilé en HLSL, avec navigation dans les fonctions et panneau IA.", "title": "Espace de travail affichant le shader de sommets DXBC fourni, décompilé en HLSL, avec navigation dans les fonctions et panneau IA.", "controls": "minimal", "annotations": [{"id": "function-list", "type": "rect", "x": 0.12, "y": 0.1, "toX": 0.33, "toY": 0.97, "label": "Fonctions et recherche"}]}
```


## Choisir un objectif {#choose-a-goal}

| Objectif | Guide |
|---|---|
| Comprendre une fonction ou retrouver des noms | [Espace de travail](doc:workspace) et [analyse native](doc:native) |
| Reconstruire une application modifiable | [Projets](doc:projects) et [reconstruction et validation](doc:reconstruction) |
| Changer une fonction dans une copie de l’application | [Remplacement de fonction](doc:patching) |
| Examiner une fonctionnalité Electron | [Investigation JavaScript et native](doc:investigation) |
| Comparer deux versions, leur réseau et leur interface | [Comportements observés](doc:observations) |
| Piloter le logiciel depuis un client IA | [IA](doc:ai) et [MCP / CLI](doc:automation) |
| Préparer une entrée console ou consulter les règles Unreal | [PS5](doc:ps5), [Xbox](doc:xbox), [Unreal](doc:unreal) |

## Interpréter les résultats {#read-results-accurately}

Le code récupéré n’est pas le projet source original. Une compilation prouve que la chaîne d’outils a accepté le projet produit ; elle ne prouve pas son comportement original. Des scénarios concordants ne couvrent que leurs interactions et assertions enregistrées. Les instructions non prises en charge, dépendances manquantes, ressources indisponibles et plateformes non testées restent des limites explicites. Une page absente de votre version n’y est pas disponible ; mettre à jour le code de l’application n’installe pas ses moteurs optionnels.
