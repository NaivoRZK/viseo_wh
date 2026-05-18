# Commandes pour lancer le serveur Flask

## 1. Activer l'environnement virtuel

```bash
source venv/bin/activate
```

## 2. Installer les dépendances et le package

```bash
pip install -r requirements.txt
pip install -e .
```

## 3. Lancer le serveur

**Méthode 1 — Module Python :**
```bash
python -m src.viseo_wh.entrypoints.auth_routes
```

**Méthode 2 — Flask CLI :**
```bash
export FLASK_APP=src/viseo_wh/entrypoints/auth_routes.py
export FLASK_DEBUG=1
flask run --port 5000
```

---

- Le serveur tourne sur `http://localhost:5000`
- Odoo configuré via `.env` : `http://10.68.38.9:5173`
