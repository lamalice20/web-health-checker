# 🌐 Web Health Checker

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**L'outil ultime pour monitorer la santé de vos sites web** avec une interface CLI pro et des fonctionnalités avancées.

# 🧭 Nouveautés a venir
- **🔓 Accès a un site local permettant de ``gérer les scans actifs``**
- **📈 Ajout de graphique pour voir la quantité des sites qui répondent et ceux qui ne répondent pas**

- **📢 Une release sort bientôt avec l'arriver de ``Web Health Checker`` en version exe !!!**
- **⚡ Ajout de module pour l'intégrer directement a votre code python de manière simple et documenté**

## ℹ️ Les différentes commandes actuelle si utilisation de python
```bash
# tester le status d'un site directement
python main.py https://exemple.com/

#tester les urls fournie depuis un fichier texte
python main.py --file urls.txt

#test le status et les paramètres d'un site
python main.py --full https://exemple.com/
```




## ✨ Fonctionnalités Premium

- ✅ **Vérification en temps réel** des sites web
- 🔍 **Scan complet** (HTTP, SSL, DNS, Redirections)
- 🚀 **Parallélisation** des vérifications (jusqu'à 5 simultanées ou plus grace au InterpreterPoolExecutor )

- 📊 **Tableaux interactifs** avec [Rich](https://github.com/Textualize/rich)
- 📁 **Export CSV automatique** avec timestamp
- 🔔 **Détection intelligente** des problèmes
- 🎨 **Interface pro** avec couleurs et emojis


## 🤔 Ou sera documenté les releases ?
**Elles seront documenté sur le wiki de ce projet**

## 🛠 Installation

1. Clonez le dépôt depuis chez vous:
```bash
git clone https://github.com/lamalice20/web-health-checker.git
cd web-health-checker
```