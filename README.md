# 🔄 Convertisseur Babelio → Margins

Ce script Python convertit automatiquement ton export Babelio en format compatible avec **Margins** (via le format d'import Goodreads).

## 📋 Comment ça marche ?

### Étape 1 : Exporter depuis Babelio
1. Connecte-toi sur [babelio.com](https://www.babelio.com)
2. Va dans **Profil** > **Paramétrer le compte** > **Paramètres**
3. Clique sur **"Exporter ma bibliothèque"**
4. Télécharge le fichier CSV

### Étape 2 : Convertir avec le script
```bash
python babelio_to_margins.py ton_export_babelio.csv
```

Le script va créer un fichier `ton_export_babelio_margins.csv` prêt pour l'import.

### Étape 3 : Importer dans Margins
1. Ouvre l'app **Margins**
2. Va dans **Settings** > **Import**
3. Sélectionne **Goodreads** comme source
4. Upload le fichier `_margins.csv` généré

## 🔧 Ce que le script convertit

| Donnée Babelio | → | Donnée Margins |
|----------------|---|----------------|
| Titre | → | Title |
| Auteur | → | Author |
| ISBN/EAN | → | ISBN/ISBN13 |
| Note | → | My Rating (1-5) |
| Date de lecture | → | Date Read |
| Critique | → | My Review |
| Statut (lu/à lire/en cours) | → | Exclusive Shelf |

## ⚡ Fonctionnalités

- ✅ Détection automatique des colonnes
- ✅ Conversion des notes (échelle 1-5)
- ✅ Conversion des dates (format français → international)
- ✅ Mapping des statuts de lecture
- ✅ Support UTF-8 et encodages européens
- ✅ Détection automatique du séparateur CSV

## 🐍 Prérequis

- Python 3.6 ou supérieur
- Aucune dépendance externe (utilise uniquement la bibliothèque standard)

## 💡 Notes

- Si certaines données manquent dans ton export Babelio, elles seront simplement laissées vides
- Les ISBN permettent à Margins de récupérer automatiquement les couvertures
- Le script préserve tes critiques et notes

## 🤔 En cas de problème

Si le script ne détecte pas correctement les colonnes, tu peux :
1. Ouvrir ton export Babelio dans Excel/Google Sheets
2. Renommer les colonnes avec les noms standards : `Titre`, `Auteur`, `ISBN`, `Note`, `Date de lecture`, `Statut`
3. Relancer le script

---
Créé avec ❤️ pour la migration vers Margins
