# 🚀 To-Do App Pro — Application de gestion de tâches (Streamlit)

## 📌 Présentation
**To-Do App Pro** est une application web interactive développée en **Python** avec le framework **Streamlit**, permettant de gérer efficacement des listes de tâches et de courses.

Le projet répond à un besoin simple mais essentiel : **organiser ses activités quotidiennes**, tout en garantissant une **persistance des données** et une **expérience utilisateur fluide**, sans recourir à une base de données SQL.

---

## 🎯 Objectifs du projet
- Centraliser la gestion des tâches quotidiennes et des listes de courses
- Garantir la persistance des données dans le temps
- Automatiser l’archivage journalier des tâches
- Offrir un suivi simple de la productivité
- Explorer les capacités avancées de Streamlit

---

## 🛠️ Stack technique
- **Langage** : Python 3.10+
- **Framework UI** : Streamlit
- **Stockage** : Fichiers JSON
- **Gestion d’état** : `st.session_state`
- **Visualisation** : `st.bar_chart`

---

## ⚙️ Architecture & fonctionnement

### 🔹 Persistance locale & migration des données
- Les données sont stockées dans un fichier `data.json`
- Au démarrage, l’application vérifie la structure du fichier
- Les champs manquants sont automatiquement ajoutés (migration de schéma)
- Cette logique garantit une **compatibilité ascendante** lors des évolutions de l’application

---

### 🔹 Archivage automatique quotidien (Daily Rollover)
- Comparaison de la date système avec `last_opened_date`
- Si une nouvelle journée est détectée :
  - Les tâches de la veille sont automatiquement archivées
  - La liste active est réinitialisée pour la nouvelle journée
- L’historique est conservé par liste

---

### 🔹 Gestion d’état avancée
- Support de **multi-listes** avec identifiants uniques (UUID)
- Chaque liste possède son propre historique
- Édition des tâches directement dans l’interface via `st.popover`
- Expérience utilisateur fluide sans rechargement de page

---

## 📊 Analytics & visualisation
- Visualisation de la productivité par catégorie
- Analyse simple des habitudes quotidiennes
- Transformation d’une simple to-do list en **outil d’analyse personnelle**

---

## 📂 Structure du projet
```text
├── app.py
├── data.json
├── utils/
│   ├── data_manager.py
│   └── helpers.py
├── assets/
│   └── screenshots/
├── requirements.txt
└── README.md

##  installation du projet

- pip install -r requirements.txt
- streamlit run app.py
