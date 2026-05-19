import logging
import xmlrpc.client
import os
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)

class OdooRepository:
    def __init__(self, url=None, db=None):
        self.url = url or os.getenv("ODOO_URL")
        self.db = db or os.getenv("ODOO_DB")
        self.common = xmlrpc.client.ServerProxy(f"{self.url}/xmlrpc/2/common")
        self.models = xmlrpc.client.ServerProxy(f"{self.url}/xmlrpc/2/object")
        self._admin_uid = None
        self._admin_pwd = os.getenv("ODOO_ADMIN_PASSWORD", "admin")

    def get_user_by_credentials(self, login: str, password: str):
        try:
            uid = self.common.authenticate(self.db, login, password, {})
            if not uid:
                return None

            # On lit les infos de l'utilisateur via le proxy 'models'
            raw_data = self.models.execute_kw(
                self.db, uid, password, 
                'res.users', 'read', 
                [[uid]], 
                {'fields': ['id', 'login', 'email']}
            )
            
            return {
                "id": raw_data[0]['id'],
                "email": raw_data[0].get('email') or raw_data[0]['login'],
                "login": raw_data[0]['login']
            }
        except Exception:
            return None

    def get_employee_by_pin(self, pin: str):
        try:
            admin_uid = self.common.authenticate(
                self.db,
                os.getenv("ODOO_ADMIN_LOGIN", "admin"),
                os.getenv("ODOO_ADMIN_PASSWORD", "admin"),
                {}
            )
            if not admin_uid:
                return None

            employees = self.models.execute_kw(
                self.db, admin_uid,
                os.getenv("ODOO_ADMIN_PASSWORD", "admin"),
                'hr.employee', 'search_read',
                [[('pin', '=', pin)]],
                {'fields': ['id', 'name', 'pin', 'work_email', 'user_id']}
            )

            if not employees:
                return None

            employee = employees[0]
            return {
                "employee_id": employee['id'],
                "name": employee.get('name', ''),
                "pin": employee.get('pin', ''),
                "work_email": employee.get('work_email', ''),
                "user_id": employee.get('user_id', [False, ''])[0] if employee.get('user_id') else None
            }
        except Exception:
            return None

    # ──────────────────────────────
    # Depot CRUD
    # ──────────────────────────────

    def _get_admin_uid(self):
        if self._admin_uid is not None:
            return self._admin_uid
        login = os.getenv("ODOO_ADMIN_LOGIN", "admin")
        self._admin_uid = self.common.authenticate(
            self.db, login, self._admin_pwd, {},
        )
        if not self._admin_uid:
            raise Exception("Impossible de s'authentifier en tant qu'administrateur Odoo.")
        return self._admin_uid

    def create_depot(self, num_depot: int, nom_depot: str, contenu_depot: str, usr: str) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            depot_id = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.depot", "create",
                [{
                    "num_depot": num_depot,
                    "nom_depot": nom_depot,
                    "contenu_depot": contenu_depot,
                    "usr": usr,
                }],
            )

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.depot", "read",
                [[depot_id]],
                {"fields": ["id", "num_depot", "nom_depot", "contenu_depot", "usr"]},
            )
            return {
                "id": raw[0]["id"],
                "num_depot": raw[0]["num_depot"],
                "nom_depot": raw[0].get("nom_depot", ""),
                "contenu_depot": raw[0].get("contenu_depot", ""),
                "usr": raw[0].get("usr", ""),
            }
        except Exception:
            return None

    def get_depot(self, num_depot: int) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.depot", "search_read",
                [[("num_depot", "=", num_depot)]],
                {"fields": ["id", "num_depot", "nom_depot", "contenu_depot", "usr"], "limit": 1},
            )

            if not raw:
                return None

            return {
                "id": raw[0]["id"],
                "num_depot": raw[0]["num_depot"],
                "nom_depot": raw[0].get("nom_depot", ""),
                "contenu_depot": raw[0].get("contenu_depot", ""),
                "usr": raw[0].get("usr", ""),
            }
        except Exception:
            return None

    def search_depots(self, nom: str | None = None, usr: str | None = None) -> list[dict]:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            domain = []
            if nom:
                domain.append(("nom_depot", "ilike", nom))
            if usr:
                domain.append(("usr", "=", usr))

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.depot", "search_read",
                [domain],
                {"fields": ["id", "num_depot", "nom_depot", "contenu_depot", "usr"]},
            )

            return [
                {
                    "id": r["id"],
                    "num_depot": r["num_depot"],
                    "nom_depot": r.get("nom_depot", ""),
                    "contenu_depot": r.get("contenu_depot", ""),
                    "usr": r.get("usr", ""),
                }
                for r in raw
            ]
        except Exception:
            return []

    def update_depot(self, num_depot: int, nom_depot: str | None = None, contenu_depot: str | None = None, usr: str | None = None) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            depot_ids = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.depot", "search",
                [[("num_depot", "=", num_depot)]],
            )

            if not depot_ids:
                return None

            vals = {}
            if nom_depot is not None:
                vals["nom_depot"] = nom_depot
            if contenu_depot is not None:
                vals["contenu_depot"] = contenu_depot
            if usr is not None:
                vals["usr"] = usr

            if vals:
                self.models.execute_kw(
                    self.db, uid, admin_pwd,
                    "depot.depot", "write",
                    [[depot_ids[0]], vals],
                )

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.depot", "read",
                [[depot_ids[0]]],
                {"fields": ["id", "num_depot", "nom_depot", "contenu_depot", "usr"]},
            )
            return {
                "id": raw[0]["id"],
                "num_depot": raw[0]["num_depot"],
                "nom_depot": raw[0].get("nom_depot", ""),
                "contenu_depot": raw[0].get("contenu_depot", ""),
                "usr": raw[0].get("usr", ""),
            }
        except Exception:
            return None

    def delete_depot(self, num_depot: int) -> bool:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            depot_ids = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.depot", "search",
                [[("num_depot", "=", num_depot)]],
            )

            if not depot_ids:
                return False

            self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.depot", "unlink",
                [depot_ids],
            )
            return True
        except Exception:
            return False

    def get_depot_by_id(self, id_depot: int) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.depot", "read",
                [[id_depot]],
                {"fields": ["id", "num_depot", "nom_depot"]},
            )

            if not raw:
                return None

            return {
                "id": raw[0]["id"],
                "num_depot": raw[0]["num_depot"],
                "nom_depot": raw[0].get("nom_depot", ""),
            }
        except Exception:
            return None

    # ──────────────────────────────
    # Couloir CRUD
    # ──────────────────────────────

    def create_couloir(self, num_couloir: str, nom_couloir: str, id_depot: int | None, num_depot: str) -> dict | None:
        uid = self._get_admin_uid()
        admin_pwd = self._admin_pwd

        vals = {
            "num_couloir": num_couloir,
            "nom_couloir": nom_couloir,
            "num_depot": num_depot,
        }
        if id_depot is not None:
            vals["id_depot"] = id_depot

        couloir_id = self.models.execute_kw(
            self.db, uid, admin_pwd,
            "depot.couloir", "create",
            [vals],
        )

        raw = self.models.execute_kw(
            self.db, uid, admin_pwd,
            "depot.couloir", "read",
            [[couloir_id]],
            {"fields": ["num_couloir", "nom_couloir", "id_depot", "num_depot"]},
        )
        id_depot_val = raw[0].get("id_depot")
        return {
            "num_couloir": raw[0]["num_couloir"],
            "nom_couloir": raw[0].get("nom_couloir", ""),
            "id_depot": id_depot_val[0] if isinstance(id_depot_val, (list, tuple)) else id_depot_val,
            "num_depot": raw[0].get("num_depot", ""),
        }

    def create_couloirs_batch(self, couloirs_data: list[dict]) -> list[dict]:
        uid = self._get_admin_uid()
        admin_pwd = self._admin_pwd
        fields = ["num_couloir", "nom_couloir", "id_depot", "num_depot"]

        created_ids = []
        for vals in couloirs_data:
            couloir_id = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.couloir", "create",
                [vals],
            )
            created_ids.append(couloir_id)

        if not created_ids:
            return []

        raw = self.models.execute_kw(
            self.db, uid, admin_pwd,
            "depot.couloir", "read",
            [created_ids],
            {"fields": fields},
        )

        result = []
        for r in raw:
            id_depot_val = r.get("id_depot")
            result.append({
                "num_couloir": r["num_couloir"],
                "nom_couloir": r.get("nom_couloir", ""),
                "id_depot": id_depot_val[0] if isinstance(id_depot_val, (list, tuple)) else id_depot_val,
                "num_depot": r.get("num_depot", ""),
            })
        return result

    def get_couloir(self, num_couloir: str) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.couloir", "search_read",
                [[("num_couloir", "=", num_couloir)]],
                {"fields": ["num_couloir", "nom_couloir", "id_depot", "num_depot"], "limit": 1},
            )

            if not raw:
                return None

            id_depot_val = raw[0].get("id_depot")
            return {
                "num_couloir": raw[0]["num_couloir"],
                "nom_couloir": raw[0].get("nom_couloir", ""),
                "id_depot": id_depot_val[0] if isinstance(id_depot_val, (list, tuple)) else id_depot_val,
                "num_depot": raw[0].get("num_depot", ""),
            }
        except Exception:
            return None

    def search_couloirs(self, num_couloir: str | None = None, nom_couloir: str | None = None, id_depot: int | None = None) -> list[dict]:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            domain = []
            if num_couloir:
                domain.append(("num_couloir", "ilike", num_couloir))
            if nom_couloir:
                domain.append(("nom_couloir", "ilike", nom_couloir))
            if id_depot is not None:
                domain.append(("id_depot", "=", id_depot))

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.couloir", "search_read",
                [domain],
                {"fields": ["num_couloir", "nom_couloir", "id_depot", "num_depot"]},
            )

            results = []
            for r in raw:
                id_depot_val = r.get("id_depot")
                results.append({
                    "num_couloir": r["num_couloir"],
                    "nom_couloir": r.get("nom_couloir", ""),
                    "id_depot": id_depot_val[0] if isinstance(id_depot_val, (list, tuple)) else id_depot_val,
                    "num_depot": r.get("num_depot", ""),
                })
            return results
        except Exception:
            return []

    def update_couloir(self, num_couloir: str, nom_couloir: str | None = None, id_depot: int | None = None, num_depot: str | None = None) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            couloir_ids = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.couloir", "search",
                [[("num_couloir", "=", num_couloir)]],
            )

            if not couloir_ids:
                return None

            vals = {}
            if nom_couloir is not None:
                vals["nom_couloir"] = nom_couloir
            if id_depot is not None:
                vals["id_depot"] = id_depot
            if num_depot is not None:
                vals["num_depot"] = num_depot

            if vals:
                self.models.execute_kw(
                    self.db, uid, admin_pwd,
                    "depot.couloir", "write",
                    [[couloir_ids[0]], vals],
                )

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.couloir", "read",
                [[couloir_ids[0]]],
                {"fields": ["num_couloir", "nom_couloir", "id_depot", "num_depot"]},
            )
            id_depot_val = raw[0].get("id_depot")
            return {
                "num_couloir": raw[0]["num_couloir"],
                "nom_couloir": raw[0].get("nom_couloir", ""),
                "id_depot": id_depot_val[0] if isinstance(id_depot_val, (list, tuple)) else id_depot_val,
                "num_depot": raw[0].get("num_depot", ""),
            }
        except Exception:
            return None

    def delete_couloir(self, num_couloir: str) -> bool:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            couloir_ids = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.couloir", "search",
                [[("num_couloir", "=", num_couloir)]],
            )

            if not couloir_ids:
                return False

            self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.couloir", "unlink",
                [couloir_ids],
            )
            return True
        except Exception:
            return False

    # ──────────────────────────────
    # Rack CRUD
    # ──────────────────────────────

    def create_rack(self, num_rack: str, num_couloir: int, num_rack_dans_couloir: int,
                    nb_rangee: int, nb_niveau: int, charge_max: float,
                    hauteur_case: float, largeur_case: float, profondeur_case: float) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            vals = {
                "num_rack": num_rack,
                "num_couloir": num_couloir,
                "num_rack_dans_couloir": num_rack_dans_couloir,
                "nb_rangee": nb_rangee,
                "nb_niveau": nb_niveau,
                "charge_max": charge_max,
                "hauteur_case": hauteur_case,
                "largeur_case": largeur_case,
                "profondeur_case": profondeur_case,
            }

            rack_id = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.rack", "create",
                [vals],
            )

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.rack", "read",
                [[rack_id]],
                {
                    "fields": [
                        "num_rack", "num_couloir", "num_rack_dans_couloir",
                        "nb_rangee", "nb_niveau", "charge_max",
                        "hauteur_case", "largeur_case", "profondeur_case",
                        "nb_cases", "volume_case", "charge_max_case",
                    ]
                },
            )
            return self._format_rack(raw[0])
        except Exception:
            return None

    def create_racks_batch(self, racks_data: list[dict]) -> list[dict]:
        uid = self._get_admin_uid()
        admin_pwd = self._admin_pwd
        fields = [
            "num_rack", "num_couloir", "num_rack_dans_couloir",
            "nb_rangee", "nb_niveau", "charge_max",
            "hauteur_case", "largeur_case", "profondeur_case",
            "nb_cases", "volume_case", "charge_max_case",
        ]

        created_ids = []
        for vals in racks_data:
            rack_id = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.rack", "create",
                [vals],
            )
            created_ids.append(rack_id)

        if not created_ids:
            return []

        raw = self.models.execute_kw(
            self.db, uid, admin_pwd,
            "depot.rack", "read",
            [created_ids],
            {"fields": fields},
        )
        return [self._format_rack(r) for r in raw]

    def get_rack(self, num_rack: str) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.rack", "search_read",
                [[("num_rack", "=", num_rack)]],
                {
                    "fields": [
                        "id",
                        "num_rack", "num_couloir", "num_rack_dans_couloir",
                        "nb_rangee", "nb_niveau", "charge_max",
                        "hauteur_case", "largeur_case", "profondeur_case",
                        "nb_cases", "volume_case", "charge_max_case",
                    ],
                    "limit": 1,
                },
            )

            if not raw:
                return None

            return self._format_rack(raw[0])
        except Exception:
            return None

    def search_racks(self, num_rack: str | None = None, num_couloir: int | None = None,
                     num_rack_dans_couloir: int | None = None) -> list[dict]:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            domain = []
            if num_rack:
                domain.append(("num_rack", "ilike", num_rack))
            if num_couloir is not None:
                domain.append(("num_couloir", "=", num_couloir))
            if num_rack_dans_couloir is not None:
                domain.append(("num_rack_dans_couloir", "=", num_rack_dans_couloir))

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.rack", "search_read",
                [domain],
                {
                    "fields": [
                        "num_rack", "num_couloir", "num_rack_dans_couloir",
                        "nb_rangee", "nb_niveau", "charge_max",
                        "hauteur_case", "largeur_case", "profondeur_case",
                        "nb_cases", "volume_case", "charge_max_case",
                    ],
                },
            )

            return [self._format_rack(r) for r in raw]
        except Exception:
            return []

    def update_rack(self, num_rack: str, nb_rangee: int | None = None, nb_niveau: int | None = None,
                    charge_max: float | None = None, hauteur_case: float | None = None,
                    largeur_case: float | None = None, profondeur_case: float | None = None) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            rack_ids = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.rack", "search",
                [[("num_rack", "=", num_rack)]],
            )

            if not rack_ids:
                return None

            vals = {}
            if nb_rangee is not None:
                vals["nb_rangee"] = nb_rangee
            if nb_niveau is not None:
                vals["nb_niveau"] = nb_niveau
            if charge_max is not None:
                vals["charge_max"] = charge_max
            if hauteur_case is not None:
                vals["hauteur_case"] = hauteur_case
            if largeur_case is not None:
                vals["largeur_case"] = largeur_case
            if profondeur_case is not None:
                vals["profondeur_case"] = profondeur_case

            if vals:
                self.models.execute_kw(
                    self.db, uid, admin_pwd,
                    "depot.rack", "write",
                    [[rack_ids[0]], vals],
                )

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.rack", "read",
                [[rack_ids[0]]],
                {
                    "fields": [
                        "num_rack", "num_couloir", "num_rack_dans_couloir",
                        "nb_rangee", "nb_niveau", "charge_max",
                        "hauteur_case", "largeur_case", "profondeur_case",
                        "nb_cases", "volume_case", "charge_max_case",
                    ],
                },
            )
            return self._format_rack(raw[0])
        except Exception:
            return None

    def delete_rack(self, num_rack: str) -> bool:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            rack_ids = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.rack", "search",
                [[("num_rack", "=", num_rack)]],
            )

            if not rack_ids:
                return False

            self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.rack", "unlink",
                [rack_ids],
            )
            return True
        except Exception:
            return False

    def find_couloir_id(self, num_couloir: str) -> int | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            ids = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "depot.couloir", "search",
                [[("num_couloir", "=", num_couloir)]],
            )
            return ids[0] if ids else None
        except Exception:
            return None

    def get_racks_by_couloir(self, num_couloir: int) -> list[dict]:
        return self.search_racks(num_couloir=num_couloir)

    def get_next_rack_number(self, num_couloir: int) -> int:
        racks = self.get_racks_by_couloir(num_couloir)
        if not racks:
            return 1
        return max(r["num_rack_dans_couloir"] for r in racks) + 1

    def _format_rack(self, raw: dict) -> dict:
        num_couloir_val = raw.get("num_couloir")
        return {
            "id": raw.get("id"),
            "num_rack": raw["num_rack"],
            "num_couloir": num_couloir_val[0] if isinstance(num_couloir_val, (list, tuple)) else num_couloir_val,
            "num_rack_dans_couloir": raw.get("num_rack_dans_couloir", 0),
            "nb_rangee": raw.get("nb_rangee", 1),
            "nb_niveau": raw.get("nb_niveau", 1),
            "charge_max": raw.get("charge_max", 0.0),
            "hauteur_case": raw.get("hauteur_case", 0.0),
            "largeur_case": raw.get("largeur_case", 0.0),
            "profondeur_case": raw.get("profondeur_case", 0.0),
            "nb_cases": raw.get("nb_cases", 0),
            "volume_case": raw.get("volume_case", 0.0),
            "charge_max_case": raw.get("charge_max_case", 0.0),
        }

    # ──────────────────────────────
    # Emplacement CRUD
    # ──────────────────────────────

    def create_emplacement(self, num_emplacement: str, num_rack_id: int,
                           num_niveau: int, num_rangee: str) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            vals = {
                "num_emplacement": num_emplacement,
                "num_rack_id": num_rack_id,
                "num_niveau": num_niveau,
                "num_rangee": num_rangee,
            }

            emp_id = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "stock.emplacement", "create",
                [vals],
            )

            return self._get_emplacement_by_id(emp_id, uid, admin_pwd)
        except Exception as ex:
            logger.error("Erreur création emplacement '%s' (rack_id=%s): %s",
                         num_emplacement, num_rack_id, ex)
            return None

    def get_emplacement(self, num_emplacement: str) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "stock.emplacement", "search_read",
                [[("num_emplacement", "=", num_emplacement)]],
                {"fields": self._EMP_FIELDS, "limit": 1},
            )

            if not raw:
                return None

            return self._format_emplacement(raw[0])
        except Exception:
            return None

    def search_emplacements(self, num_emplacement: str | None = None,
                            num_rack_id: int | None = None) -> list[dict]:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            domain = []
            if num_emplacement:
                domain.append(("num_emplacement", "ilike", num_emplacement))
            if num_rack_id is not None:
                domain.append(("num_rack_id", "=", num_rack_id))

            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "stock.emplacement", "search_read",
                [domain],
                {"fields": self._EMP_FIELDS},
            )

            return [self._format_emplacement(r) for r in raw]
        except Exception:
            return []

    def update_emplacement(self, num_emplacement: str,
                           volume_occupe: float | None = None,
                           volume_libre: float | None = None,
                           charge_occupee: float | None = None,
                           charge_libre: float | None = None) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            emp_ids = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "stock.emplacement", "search",
                [[("num_emplacement", "=", num_emplacement)]],
            )

            if not emp_ids:
                return None

            vals = {}
            if volume_occupe is not None:
                vals["volume_occupe"] = volume_occupe
            if volume_libre is not None:
                vals["volume_libre"] = volume_libre
            if charge_occupee is not None:
                vals["charge_occupee"] = charge_occupee
            if charge_libre is not None:
                vals["charge_libre"] = charge_libre

            if vals:
                self.models.execute_kw(
                    self.db, uid, admin_pwd,
                    "stock.emplacement", "write",
                    [[emp_ids[0]], vals],
                )

            return self._get_emplacement_by_id(emp_ids[0], uid, admin_pwd)
        except Exception:
            return None

    def delete_emplacement(self, num_emplacement: str) -> bool:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            emp_ids = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "stock.emplacement", "search",
                [[("num_emplacement", "=", num_emplacement)]],
            )

            if not emp_ids:
                return False

            self.models.execute_kw(
                self.db, uid, admin_pwd,
                "stock.emplacement", "unlink",
                [emp_ids],
            )
            return True
        except Exception:
            return False

    def get_emplacements_by_rack(self, num_rack_id: int) -> list[dict]:
        return self.search_emplacements(num_rack_id=num_rack_id)

    def update_emplacement_properties(self, num_emplacement: str) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd

            result = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "stock.emplacement", "update_properties",
                [[num_emplacement]],
            )
            return result
        except Exception:
            return None

    _EMP_FIELDS = [
        "num_emplacement", "num_rack_id", "num_niveau", "num_rangee",
        "quantite", "qrcode", "volume_occupe", "volume_libre",
        "charge_occupee", "charge_libre",
    ]

    def _get_emplacement_by_id(self, emp_id: int, uid: int, admin_pwd: str) -> dict | None:
        raw = self.models.execute_kw(
            self.db, uid, admin_pwd,
            "stock.emplacement", "read",
            [[emp_id]],
            {"fields": self._EMP_FIELDS},
        )
        if not raw:
            return None
        return self._format_emplacement(raw[0])

    def _format_emplacement(self, raw: dict) -> dict:
        rack_val = raw.get("num_rack_id")
        return {
            "num_emplacement": raw["num_emplacement"],
            "num_rack_id": rack_val[0] if isinstance(rack_val, (list, tuple)) else rack_val,
            "num_niveau": raw.get("num_niveau", 0),
            "num_rangee": raw.get("num_rangee", ""),
            "quantite": raw.get("quantite", 0),
            "qrcode": raw.get("qrcode"),
            "volume_occupe": raw.get("volume_occupe", 0.0),
            "volume_libre": raw.get("volume_libre", 0.0),
            "charge_occupee": raw.get("charge_occupee", 0.0),
            "charge_libre": raw.get("charge_libre", 0.0),
        }

    # ──────────────────────────────
    # Product / Barcode API
    # ──────────────────────────────

    _PROD_TMPL_FIELDS = ["id", "name", "default_code", "barcode"]
    _PROD_PRODUCT_FIELDS = ["id", "name", "default_code", "barcode", "product_tmpl_id"]
    _BARCODE_FIELDS = ["id", "product_id", "barcode"]

    def find_product_by_ref(self, ref: str) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.product", "search_read",
                [[("default_code", "=", ref)]],
                {"fields": self._PROD_PRODUCT_FIELDS, "limit": 1},
            )
            if raw:
                r = raw[0]
                tmpl_val = r.get("product_tmpl_id")
                return {
                    "id": r["id"],
                    "name": r.get("name", ""),
                    "default_code": r.get("default_code"),
                    "barcode": r.get("barcode"),
                    "product_tmpl_id": tmpl_val[0] if isinstance(tmpl_val, (list, tuple)) else tmpl_val,
                    "model": "product",
                }
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.template", "search_read",
                [[("default_code", "=", ref)]],
                {"fields": self._PROD_TMPL_FIELDS, "limit": 1},
            )
            if raw:
                return self._format_product_tmpl(raw[0])
        except Exception:
            pass
        return None

    def search_product_templates(self, query: str | None = None) -> list[dict]:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            domain = []
            if query:
                domain = [
                    "|", "|",
                    ("name", "ilike", query),
                    ("default_code", "ilike", query),
                    ("barcode", "ilike", query),
                ]
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.template", "search_read",
                [domain],
                {"fields": self._PROD_TMPL_FIELDS, "limit": 50},
            )
            return [self._format_product_tmpl(r) for r in raw]
        except Exception:
            return []

    def _format_product_tmpl(self, raw: dict) -> dict:
        return {
            "id": raw["id"],
            "name": raw.get("name", ""),
            "default_code": raw.get("default_code"),
            "barcode": raw.get("barcode"),
            "model": "template",
        }

    def get_product_template(self, id: int) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.template", "read",
                [[id]],
                {"fields": self._PROD_TMPL_FIELDS},
            )
            if not raw:
                return None
            return self._format_product_tmpl(raw[0])
        except Exception:
            return None

    def get_product_product(self, id: int) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.product", "read",
                [[id]],
                {"fields": self._PROD_PRODUCT_FIELDS},
            )
            if not raw:
                return None
            r = raw[0]
            tmpl_val = r.get("product_tmpl_id")
            return {
                "id": r["id"],
                "name": r.get("name", ""),
                "default_code": r.get("default_code"),
                "barcode": r.get("barcode"),
                "product_tmpl_id": tmpl_val[0] if isinstance(tmpl_val, (list, tuple)) else tmpl_val,
                "model": "product",
            }
        except Exception:
            return None

    def search_product_products(self, query: str | None = None) -> list[dict]:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            domain = []
            if query:
                domain = [
                    "|", "|",
                    ("name", "ilike", query),
                    ("default_code", "ilike", query),
                    ("barcode", "ilike", query),
                ]
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.product", "search_read",
                [domain],
                {"fields": self._PROD_PRODUCT_FIELDS, "limit": 50},
            )
            results = []
            for r in raw:
                tmpl_val = r.get("product_tmpl_id")
                results.append({
                    "id": r["id"],
                    "name": r.get("name", ""),
                    "default_code": r.get("default_code"),
                    "barcode": r.get("barcode"),
                    "product_tmpl_id": tmpl_val[0] if isinstance(tmpl_val, (list, tuple)) else tmpl_val,
                    "model": "product",
                })
            return results
        except Exception:
            return []

    def get_product_by_barcode(self, barcode: str) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.product", "search_read",
                [[("barcode", "=", barcode)]],
                {"fields": self._PROD_PRODUCT_FIELDS, "limit": 1},
            )
            if raw:
                r = raw[0]
                tmpl_val = r.get("product_tmpl_id")
                return {
                    "id": r["id"],
                    "name": r.get("name", ""),
                    "default_code": r.get("default_code"),
                    "barcode": r.get("barcode"),
                    "product_tmpl_id": tmpl_val[0] if isinstance(tmpl_val, (list, tuple)) else tmpl_val,
                    "model": "product",
                }
        except Exception:
            pass
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.template", "search_read",
                [[("barcode", "=", barcode)]],
                {"fields": self._PROD_TMPL_FIELDS, "limit": 1},
            )
            if raw:
                return self._format_product_tmpl(raw[0])
        except Exception:
            pass
        return None

    def get_barcodes_for_product(self, product_id: int) -> list[dict]:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.barcode", "search_read",
                [[("product_id", "=", product_id)]],
                {"fields": self._BARCODE_FIELDS},
            )
            results = []
            for r in raw:
                prod_val = r.get("product_id")
                results.append({
                    "id": r["id"],
                    "product_id": prod_val[0] if isinstance(prod_val, (list, tuple)) else prod_val,
                    "barcode": r.get("barcode"),
                })
            return results
        except Exception:
            return []

    def create_barcode(self, product_id: int, barcode: str) -> dict | None:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            barcode_id = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.barcode", "create",
                [{"product_id": product_id, "barcode": barcode}],
            )
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.barcode", "read",
                [[barcode_id]],
                {"fields": self._BARCODE_FIELDS},
            )
            if not raw:
                return None
            r = raw[0]
            prod_val = r.get("product_id")
            return {
                "id": r["id"],
                "product_id": prod_val[0] if isinstance(prod_val, (list, tuple)) else prod_val,
                "barcode": r.get("barcode"),
            }
        except Exception:
            return None

    def get_template_variants(self, template_id: int) -> list[dict]:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            raw = self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.product", "search_read",
                [[("product_tmpl_id", "=", template_id)]],
                {"fields": self._PROD_PRODUCT_FIELDS},
            )
            results = []
            for r in raw:
                tmpl_val = r.get("product_tmpl_id")
                results.append({
                    "id": r["id"],
                    "name": r.get("name", ""),
                    "default_code": r.get("default_code"),
                    "barcode": r.get("barcode"),
                    "product_tmpl_id": tmpl_val[0] if isinstance(tmpl_val, (list, tuple)) else tmpl_val,
                    "model": "product",
                })
            return results
        except Exception:
            return []

    def set_product_barcode(self, product_id: int, barcode: str, model: str = "product") -> bool:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            odoo_model = "product.product" if model == "product" else "product.template"
            self.models.execute_kw(
                self.db, uid, admin_pwd,
                odoo_model, "write",
                [[product_id], {"barcode": barcode}],
            )
            return True
        except Exception:
            return False

    def delete_barcode(self, barcode_id: int) -> bool:
        try:
            uid = self._get_admin_uid()
            admin_pwd = self._admin_pwd
            self.models.execute_kw(
                self.db, uid, admin_pwd,
                "product.barcode", "unlink",
                [[barcode_id]],
            )
            return True
        except Exception:
            return False