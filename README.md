# Elite Textile — Gestion de Production (Django)

Application web Django de gestion de production textile, recréée à partir du projet PyQt5 original.

## 🚀 Installation rapide

```bash
# 1. Cloner le projet
git clone <url-du-repo>
cd elite_textile

# 2. Créer un environnement virtuel
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Créer la base de données et les migrations
python manage.py migrate

# 5. Créer un superutilisateur (ou utiliser le compte par défaut)
python manage.py createsuperuser

# 6. (Optionnel) Charger les données de démonstration
python manage.py loaddata production/fixtures/demo.json

# 7. Lancer le serveur
python manage.py runserver
```

Ouvrir : http://127.0.0.1:8000

## 🔑 Compte par défaut

- **Utilisateur** : `admin`
- **Mot de passe** : `admin123`

## 📋 Fonctionnalités

| Module | Description |
|--------|-------------|
| 📊 Dashboard | KPIs, OFs récents, OFs urgents, répartition statuts |
| 📄 Ordres de Fabrication | CRUD complet, cycle de vie (Planifié → En cours → Terminé), arrêts |
| 🏭 Machines | Gestion du parc machines avec statuts |
| 👷 Opérateurs | Gestion des opérateurs et affectations |
| 📦 Produits | Catalogue produits avec catégories |
| 📁 Catégories | Gestion des catégories produits |
| ⛔ Motifs d'Arrêt | Référentiel des motifs d'arrêt |
| 📈 Rapports | Statistiques, taux de conformité, top machines/produits |

## 🏗️ Structure du projet

```
elite_textile/
├── elite_textile/         # Config Django (settings, urls)
├── production/            # App principale
│   ├── models.py          # Modèles BD (Machines, Opérateurs, Produits, OFs...)
│   ├── views.py           # Vues (logique métier)
│   ├── forms.py           # Formulaires
│   ├── urls.py            # Routes
│   └── admin.py           # Interface admin
├── templates/             # Templates HTML
│   ├── base.html          # Layout principal (sidebar)
│   ├── login.html         # Page de connexion
│   └── production/        # Templates par module
├── static/css/style.css   # Styles CSS
├── manage.py
├── requirements.txt
└── README.md
```

## 🗄️ Modèle de données

- **Catégorie** : Classification des produits
- **Machine** : Postes de production (Disponible / En maintenance / En panne)
- **Opérateur** : Personnel (Disponible / Absent / En congé)
- **Motif d'Arrêt** : Référentiel des causes d'arrêt
- **Produit** : Articles fabriqués avec temps de fabrication
- **Ordre de Fabrication** : Document central (Planifié → En cours → En pause → Terminé / Annulé)
- **Travailler** : Association Opérateur ↔ OF
- **Subir** : Arrêts subis par un OF
