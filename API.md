# API Documentation — Viseo WH

**Base URL** : `http://localhost:5000`

**Auth** : Authentification par cookies HTTP-only (`access_token` + `refresh_token`).  
Tous les endpoints protégés requièrent un `access_token` valide dans le cookie.

---

## Authentification

### POST /login
Authentification par email/mot de passe Odoo.

**Body** (JSON) :
```json
{
  "login": "user@example.com",
  "password": "securePass123"
}
```

**200** — Succès. Cookies `access_token` (15 min) + `refresh_token` (7 jours) positionnés.
```json
{
  "id": 42,
  "email": "user@example.com",
  "login": "user@example.com"
}
```

**401** — Échec.
```json
{ "error": "Authentification échouée : identifiants Odoo incorrects." }
```

---

### POST /login-pin
Authentification par code PIN employé.

**Body** (JSON) :
```json
{ "pin": "1234" }
```

**200** — Succès. Cookies `access_token` + `refresh_token` positionnés.
```json
{
  "id": 42,
  "email": "john@example.com",
  "login": "John Doe"
}
```

**401** — Échec.
```json
{ "error": "Authentification échouée : code PIN incorrect ou employé non trouvé." }
```

---

### POST /refresh
Rafraîchit la session à partir du cookie `refresh_token`.

**200** — Nouveaux cookies `access_token` + `refresh_token` positionnés.
```json
{ "message": "Token renouvelé" }
```

**401** — Refresh token manquant ou expiré.
```json
{ "error": "Refresh token manquant" }
```

---

### POST /logout
Déconnexion — supprime les cookies.

**200**
```json
{ "message": "Déconnexion réussie" }
```

---

### GET /me
Retourne l'utilisateur courant à partir du `access_token`.

**200**
```json
{
  "id": 42,
  "email": "user@example.com",
  "login": "user@example.com"
}
```

**401** — Token manquant ou expiré.
```json
{ "error": "Token d'accès manquant" }
```

---

## Dépôts (Depot CRUD)

_Tous les endpoints dépôts sont protégés par `@login_required`._

---

### POST /depots
Créer un dépôt.

**Body** (JSON) :
```json
{
  "num_depot": 101,
  "nom_depot": "Entrepôt A",
  "contenu_depot": "Pièces détachées",
  "usr": "jdoe"
}
```

**201** — Créé.
```json
{
  "num_depot": 101,
  "nom_depot": "Entrepôt A",
  "contenu_depot": "Pièces détachées",
  "usr": "jdoe"
}
```

**400** — Erreur de validation.
```json
{ "error": "Le nom du dépôt ne peut pas être vide." }
```

---

### GET /depots/:num_depot
Lire un dépôt par son numéro.

**200**
```json
{
  "num_depot": 101,
  "nom_depot": "Entrepôt A",
  "contenu_depot": "Pièces détachées",
  "usr": "jdoe"
}
```

**404**
```json
{ "error": "Dépôt numéro 999 introuvable." }
```

---

### GET /depots?nom=&usr=
Rechercher des dépôts. Les deux paramètres sont optionnels.

| Query     | Type   | Description                          |
|-----------|--------|--------------------------------------|
| `nom`     | string | Filtre `ilike` sur `nom_depot`       |
| `usr`     | string | Filtre exact sur `usr`               |

**200**
```json
[
  {
    "num_depot": 101,
    "nom_depot": "Entrepôt A",
    "contenu_depot": "Pièces détachées",
    "usr": "jdoe"
  }
]
```

---

### PUT /depots/:num_depot
Mettre à jour un dépôt (partiel — seuls les champs fournis sont modifiés).

**Body** (JSON) — tous optionnels :
```json
{
  "nom_depot": "Nouveau Nom",
  "contenu_depot": "Nouveau contenu",
  "usr": "newuser"
}
```

**200**
```json
{
  "num_depot": 101,
  "nom_depot": "Nouveau Nom",
  "contenu_depot": "Nouveau contenu",
  "usr": "newuser"
}
```

**400** — Introuvable ou validation échouée.
```json
{ "error": "Dépôt numéro 999 introuvable." }
```

---

### DELETE /depots/:num_depot
Supprimer un dépôt.

**200**
```json
{ "message": "Dépôt supprimé avec succès." }
```

**400**
```json
{ "error": "Impossible de supprimer le dépôt numéro 999." }
```

---

## Couloirs (Couloir CRUD)

_Tous les endpoints couloirs sont protégés par `@login_required`._

---

### POST /couloirs
Créer un couloir.

**Body** (JSON) :
```json
{
  "num_couloir": "C01",
  "nom_couloir": "A",
  "id_depot": 5,
  "num_depot": "100"
}
```
`id_depot` et `num_depot` sont optionnels.

**201** — Créé.
```json
{
  "num_couloir": "C01",
  "nom_couloir": "A",
  "id_depot": 5,
  "num_depot": "100"
}
```

**400** — Erreur de validation.
```json
{ "error": "Le nom du couloir ne peut pas dépasser 5 caractères." }
```

---

### GET /couloirs/:num_couloir
Lire un couloir par son numéro.

**200**
```json
{
  "num_couloir": "C01",
  "nom_couloir": "A",
  "id_depot": 5,
  "num_depot": "100"
}
```

**404**
```json
{ "error": "Couloir 'XXX' introuvable." }
```

---

### GET /couloirs?num_couloir=&nom_couloir=&id_depot=
Rechercher des couloirs. Tous les paramètres sont optionnels.

| Query          | Type   | Description                             |
|----------------|--------|-----------------------------------------|
| `num_couloir`  | string | Filtre `ilike` sur `num_couloir`        |
| `nom_couloir`  | string | Filtre `ilike` sur `nom_couloir`        |
| `id_depot`     | int    | Filtre exact sur `id_depot`             |

**200**
```json
[
  {
    "num_couloir": "C01",
    "nom_couloir": "A",
    "id_depot": 5,
    "num_depot": "100"
  }
]
```

---

### PUT /couloirs/:num_couloir
Mettre à jour un couloir (partiel).

**Body** (JSON) — tous optionnels :
```json
{
  "nom_couloir": "B",
  "id_depot": 10,
  "num_depot": "200"
}
```

**200**
```json
{
  "num_couloir": "C01",
  "nom_couloir": "B",
  "id_depot": 10,
  "num_depot": "200"
}
```

**400**
```json
{ "error": "Couloir 'XXX' introuvable." }
```

---

### DELETE /couloirs/:num_couloir
Supprimer un couloir.

**200**
```json
{ "message": "Couloir supprimé avec succès." }
```

**400**
```json
{ "error": "Impossible de supprimer le couloir 'XXX'." }
```

---

## Racks (Rack CRUD)

_Tous les endpoints racks sont protégés par `@login_required`._

---

### POST /racks
Créer un rack.

**Body** (JSON) :
```json
{
  "num_rack": "C011",
  "num_couloir": 5,
  "num_rack_dans_couloir": 1,
  "nb_rangee": 3,
  "nb_niveau": 4,
  "charge_max": 500.0,
  "hauteur_case": 0.5,
  "largeur_case": 0.4,
  "profondeur_case": 0.3
}
```

Support du mode `auto_generate` (génère automatiquement `num_rack` et `num_rack_dans_couloir`) :
```json
{
  "auto_generate": true,
  "num_couloir": 5,
  "couloir_num_couloir": "C01",
  "nb_rangee": 2,
  "nb_niveau": 3,
  "charge_max": 300.0,
  "hauteur_case": 0.5,
  "largeur_case": 0.4,
  "profondeur_case": 0.3
}
```

**201** — Créé.
```json
{
  "num_rack": "C011",
  "num_couloir": 5,
  "num_rack_dans_couloir": 1,
  "nb_rangee": 3,
  "nb_niveau": 4,
  "charge_max": 500.0,
  "hauteur_case": 0.5,
  "largeur_case": 0.4,
  "profondeur_case": 0.3,
  "nb_cases": 12,
  "volume_case": 0.06,
  "charge_max_case": 41.67
}
```

**400** — Erreur de validation.
```json
{ "error": "Le nombre de rangées doit être au moins 1." }
```

---

### GET /racks/:num_rack
Lire un rack par son numéro.

**200**
```json
{
  "num_rack": "C011",
  "num_couloir": 5,
  "num_rack_dans_couloir": 1,
  "nb_rangee": 3,
  "nb_niveau": 4,
  "charge_max": 500.0,
  "hauteur_case": 0.5,
  "largeur_case": 0.4,
  "profondeur_case": 0.3,
  "nb_cases": 12,
  "volume_case": 0.06,
  "charge_max_case": 41.67
}
```

**404**
```json
{ "error": "Rack 'XXX' introuvable." }
```

---

### GET /racks?num_rack=&num_couloir=&num_rack_dans_couloir=
Rechercher des racks. Tous les paramètres sont optionnels.

| Query                  | Type   | Description                           |
|------------------------|--------|---------------------------------------|
| `num_rack`             | string | Filtre `ilike` sur `num_rack`         |
| `num_couloir`          | int    | Filtre exact sur `num_couloir` (ID)   |
| `num_rack_dans_couloir`| int    | Filtre exact sur position             |

**200**
```json
[
  {
    "num_rack": "C011",
    "num_couloir": 5,
    "num_rack_dans_couloir": 1,
    "nb_rangee": 3,
    "nb_niveau": 4,
    "charge_max": 500.0,
    "hauteur_case": 0.5,
    "largeur_case": 0.4,
    "profondeur_case": 0.3,
    "nb_cases": 12,
    "volume_case": 0.06,
    "charge_max_case": 41.67
  }
]
```

---

### PUT /racks/:num_rack
Mettre à jour un rack (partiel).

**Body** (JSON) — tous optionnels :
```json
{
  "nb_rangee": 4,
  "nb_niveau": 5,
  "charge_max": 600.0,
  "hauteur_case": 0.6,
  "largeur_case": 0.5,
  "profondeur_case": 0.4
}
```

**200**
```json
{
  "num_rack": "C011",
  "num_couloir": 5,
  "num_rack_dans_couloir": 1,
  "nb_rangee": 4,
  "nb_niveau": 5,
  "charge_max": 600.0,
  "hauteur_case": 0.6,
  "largeur_case": 0.5,
  "profondeur_case": 0.4,
  "nb_cases": 20,
  "volume_case": 0.12,
  "charge_max_case": 30.0
}
```

**400**
```json
{ "error": "Rack 'XXX' introuvable." }
```

---

### DELETE /racks/:num_rack
Supprimer un rack.

**200**
```json
{ "message": "Rack supprimé avec succès." }
```

**400**
```json
{ "error": "Impossible de supprimer le rack 'XXX'." }
```

---

### GET /racks/by-couloir/:num_couloir
Lister tous les racks d'un couloir (par ID Odoo).

**200**
```json
[
  {
    "num_rack": "C011",
    "num_couloir": 5,
    "num_rack_dans_couloir": 1,
    "nb_rangee": 3,
    "nb_niveau": 4,
    "charge_max": 500.0,
    "hauteur_case": 0.5,
    "largeur_case": 0.4,
    "profondeur_case": 0.3,
    "nb_cases": 12,
    "volume_case": 0.06,
    "charge_max_case": 41.67
  }
]
```

---

## Emplacements (Emplacement CRUD)

_Tous les endpoints emplacements sont protégés par `@login_required`._

---

### POST /emplacements
Créer un emplacement.

**Body** (JSON) :
```json
{
  "num_emplacement": "C011A0",
  "num_rack_id": 5,
  "num_niveau": 0,
  "num_rangee": "A"
}
```

**201** — Créé.
```json
{
  "num_emplacement": "C011A0",
  "num_rack_id": 5,
  "num_niveau": 0,
  "num_rangee": "A",
  "quantite": 0,
  "volume_occupe": 0.0,
  "volume_libre": 2.0,
  "charge_occupee": 0.0,
  "charge_libre": 50.0
}
```

**400**
```json
{ "error": "La rangée doit être un seul caractère." }
```

---

### GET /emplacements/:num_emplacement
Lire un emplacement par son numéro.

**200**
```json
{
  "num_emplacement": "C011A0",
  "num_rack_id": 5,
  "num_niveau": 0,
  "num_rangee": "A",
  "quantite": 10,
  "volume_occupe": 0.5,
  "volume_libre": 1.5,
  "charge_occupee": 10.0,
  "charge_libre": 40.0
}
```

**404**
```json
{ "error": "Emplacement 'XXX' introuvable." }
```

---

### GET /emplacements?num_emplacement=&num_rack_id=
Rechercher des emplacements. Tous les paramètres sont optionnels.

| Query              | Type   | Description                          |
|--------------------|--------|--------------------------------------|
| `num_emplacement`  | string | Filtre `ilike` sur `num_emplacement` |
| `num_rack_id`      | int    | Filtre exact sur `num_rack_id`       |

**200**
```json
[
  {
    "num_emplacement": "C011A0",
    "num_rack_id": 5,
    "num_niveau": 0,
    "num_rangee": "A",
    "quantite": 10,
    "volume_occupe": 0.5,
    "volume_libre": 1.5,
    "charge_occupee": 10.0,
    "charge_libre": 40.0
  }
]
```

---

### PUT /emplacements/:num_emplacement
Mettre à jour les propriétés physiques d'un emplacement (partiel).

**Body** (JSON) — tous optionnels :
```json
{
  "volume_occupe": 1.0,
  "volume_libre": 1.0,
  "charge_occupee": 20.0,
  "charge_libre": 30.0
}
```

**200**
```json
{
  "num_emplacement": "C011A0",
  "num_rack_id": 5,
  "num_niveau": 0,
  "num_rangee": "A",
  "quantite": 10,
  "volume_occupe": 1.0,
  "volume_libre": 1.0,
  "charge_occupee": 20.0,
  "charge_libre": 30.0
}
```

**400**
```json
{ "error": "Emplacement 'XXX' introuvable." }
```

---

### DELETE /emplacements/:num_emplacement
Supprimer un emplacement.

**200**
```json
{ "message": "Emplacement supprimé avec succès." }
```

**400**
```json
{ "error": "Impossible de supprimer l'emplacement 'XXX'." }
```

---

### GET /emplacements/by-rack/:num_rack_id
Lister tous les emplacements d'un rack (par ID Odoo).

**200**
```json
[
  {
    "num_emplacement": "C011A0",
    "num_rack_id": 5,
    "num_niveau": 0,
    "num_rangee": "A",
    "quantite": 10,
    "volume_occupe": 0.5,
    "volume_libre": 1.5,
    "charge_occupee": 10.0,
    "charge_libre": 40.0
  }
]
```

---

### POST /emplacements/generate/:num_rack
Générer automatiquement tous les emplacements d'un rack (selon `nb_rangee` x `nb_niveau`) avec QR codes.

**201** — Créé.
```json
{
  "success": true,
  "emplacements": [
    {
      "num_emplacement": "C011A0",
      "qr_code_base64": "iVBORw0KGgo..."
    },
    {
      "num_emplacement": "C011A1",
      "qr_code_base64": "iVBORw0KGgo..."
    },
    {
      "num_emplacement": "C011B0",
      "qr_code_base64": "iVBORw0KGgo..."
    }
  ]
}
```

**400**
```json
{ "error": "Rack 'XXX' introuvable." }
```

---

### POST /emplacements/:num_emplacement/properties
Déclencher le recalcul des propriétés (volume/charge/quantité) depuis Odoo via `update_properties`.

**200**
```json
{ "success": true }
```

**400**
```json
{ "error": "Capacité maximale dépassée" }
```

---

## Cookies

| Cookie          | Type   | Durée      | HTTP-only |
|-----------------|--------|------------|-----------|
| `access_token`  | JWT    | 15 minutes | Oui       |
| `refresh_token` | JWT    | 7 jours    | Oui       |

Le frontend doit envoyer les cookies automatiquement (credentials: "include" ou "same-origin").

## CORS

Origines autorisées :
- `http://localhost:3000`
- `http://127.0.0.1:3000`
- `http://10.68.38.9:3000`
