# 🌐 Web Health Checker Pro

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**L'outil ultime pour monitorer la santé de vos sites web** avec une interface CLI pro et des fonctionnalités avancées.

## Commande Possible
```bash
# tester tout le status d'un site directement
python main.py https://exemple.com/

#tester tout les urls entrer dans un fichier texte
python main.py --file urls.txt

#test tout les paramètre d'un site
python main.py --full https://exemple.com/
```


## ✨ Fonctionnalités Premium

- ✅ **Vérification en temps réel** des sites web
- 🔍 **Scan complet** (HTTP, SSL, DNS, Redirections)
- 🚀 **Parallélisation** des vérifications (jusqu'à 5 simultanées)
- 📊 **Tableaux interactifs** avec [Rich](https://github.com/Textualize/rich)
- 📁 **Export CSV automatique** avec timestamp
- 🔔 **Détection intelligente** des problèmes
- 🎨 **Interface pro** avec couleurs et emojis

## 🛠 Installation

1. Clonez le dépôt :
```bash
git clone https://github.com/votreuser/web-health-checker.git
cd web-health-checker