from .common import login_required


def create_rack_routes(app, repo):
    from flask import request, jsonify
    from viseo_wh.service_layer.rack import (
        create_rack, get_rack, search_racks,
        update_rack, delete_rack, get_racks_by_couloir,
        create_multiple_racks,
    )

    @app.route('/racks', methods=['POST'])
    @login_required
    def rack_create():
        data = request.json or {}
        try:
            num_couloir_str = data.get("num_couloir")
            if not num_couloir_str:
                return jsonify({"error": "num_couloir requis"}), 400

            couloir_id = repo.find_couloir_id(num_couloir_str)
            if couloir_id is None:
                return jsonify({"error": f"Couloir '{num_couloir_str}' introuvable"}), 400

            auto_generate = data.get("auto_generate", False)

            if auto_generate:
                couloir_num = data.get("couloir_num_couloir")
                if not couloir_num:
                    return jsonify({"error": "couloir_num_couloir requis pour auto_generate"}), 400

                nombre = data.get("nombre", 1)

                if nombre > 1:
                    racks = create_multiple_racks(
                        num_couloir=couloir_id,
                        couloir_num_couloir=couloir_num,
                        nombre=nombre,
                        nb_rangee=data.get("nb_rangee", 1),
                        nb_niveau=data.get("nb_niveau", 1),
                        charge_max=data.get("charge_max", 0.0),
                        hauteur_case=data.get("hauteur_case", 0.0),
                        largeur_case=data.get("largeur_case", 0.0),
                        profondeur_case=data.get("profondeur_case", 0.0),
                        repo=repo,
                    )
                    return jsonify([
                        {
                            "num_rack": r.num_rack,
                            "num_couloir": r.num_couloir,
                            "num_rack_dans_couloir": r.num_rack_dans_couloir,
                            "nb_rangee": r.nb_rangee,
                            "nb_niveau": r.nb_niveau,
                            "charge_max": r.charge_max,
                            "hauteur_case": r.hauteur_case,
                            "largeur_case": r.largeur_case,
                            "profondeur_case": r.profondeur_case,
                            "nb_cases": r.nb_cases,
                            "volume_case": r.volume_case,
                            "charge_max_case": r.charge_max_case,
                        }
                        for r in racks
                    ]), 201

                rack_dans_couloir = repo.get_next_rack_number(couloir_id)
                num_rack = f"{couloir_num.upper()}{rack_dans_couloir}"
                data["num_rack"] = num_rack
                data["num_rack_dans_couloir"] = rack_dans_couloir

            rack = create_rack(
                num_rack=data.get("num_rack", ""),
                num_couloir=couloir_id,
                num_rack_dans_couloir=data.get("num_rack_dans_couloir", 0),
                nb_rangee=data.get("nb_rangee", 1),
                nb_niveau=data.get("nb_niveau", 1),
                charge_max=data.get("charge_max", 0.0),
                hauteur_case=data.get("hauteur_case", 0.0),
                largeur_case=data.get("largeur_case", 0.0),
                profondeur_case=data.get("profondeur_case", 0.0),
                repo=repo,
            )
            return jsonify({
                "num_rack": rack.num_rack,
                "num_couloir": rack.num_couloir,
                "num_rack_dans_couloir": rack.num_rack_dans_couloir,
                "nb_rangee": rack.nb_rangee,
                "nb_niveau": rack.nb_niveau,
                "charge_max": rack.charge_max,
                "hauteur_case": rack.hauteur_case,
                "largeur_case": rack.largeur_case,
                "profondeur_case": rack.profondeur_case,
                "nb_cases": rack.nb_cases,
                "volume_case": rack.volume_case,
                "charge_max_case": rack.charge_max_case,
            }), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/racks/<num_rack>', methods=['GET'])
    @login_required
    def rack_get(num_rack):
        try:
            rack = get_rack(num_rack=num_rack, repo=repo)
            return jsonify({
                "num_rack": rack.num_rack,
                "num_couloir": rack.num_couloir,
                "num_rack_dans_couloir": rack.num_rack_dans_couloir,
                "nb_rangee": rack.nb_rangee,
                "nb_niveau": rack.nb_niveau,
                "charge_max": rack.charge_max,
                "hauteur_case": rack.hauteur_case,
                "largeur_case": rack.largeur_case,
                "profondeur_case": rack.profondeur_case,
                "nb_cases": rack.nb_cases,
                "volume_case": rack.volume_case,
                "charge_max_case": rack.charge_max_case,
            }), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 404

    @app.route('/racks', methods=['GET'])
    @login_required
    def rack_search():
        num_rack = request.args.get("num_rack")
        num_couloir_str = request.args.get("num_couloir")
        num_couloir = None
        if num_couloir_str:
            couloir_id = repo.find_couloir_id(num_couloir_str)
            if couloir_id is not None:
                num_couloir = couloir_id
        num_rack_dans_couloir = request.args.get("num_rack_dans_couloir", type=int)
        try:
            results = search_racks(
                num_rack=num_rack,
                num_couloir=num_couloir,
                num_rack_dans_couloir=num_rack_dans_couloir,
                repo=repo,
            )
            return jsonify([
                {
                    "num_rack": r.num_rack,
                    "num_couloir": r.num_couloir,
                    "num_rack_dans_couloir": r.num_rack_dans_couloir,
                    "nb_rangee": r.nb_rangee,
                    "nb_niveau": r.nb_niveau,
                    "charge_max": r.charge_max,
                    "hauteur_case": r.hauteur_case,
                    "largeur_case": r.largeur_case,
                    "profondeur_case": r.profondeur_case,
                    "nb_cases": r.nb_cases,
                    "volume_case": r.volume_case,
                    "charge_max_case": r.charge_max_case,
                }
                for r in results
            ]), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/racks/<num_rack>', methods=['PUT'])
    @login_required
    def rack_update(num_rack):
        data = request.json or {}
        try:
            rack = update_rack(
                num_rack=num_rack,
                nb_rangee=data.get("nb_rangee"),
                nb_niveau=data.get("nb_niveau"),
                charge_max=data.get("charge_max"),
                hauteur_case=data.get("hauteur_case"),
                largeur_case=data.get("largeur_case"),
                profondeur_case=data.get("profondeur_case"),
                repo=repo,
            )
            return jsonify({
                "num_rack": rack.num_rack,
                "num_couloir": rack.num_couloir,
                "num_rack_dans_couloir": rack.num_rack_dans_couloir,
                "nb_rangee": rack.nb_rangee,
                "nb_niveau": rack.nb_niveau,
                "charge_max": rack.charge_max,
                "hauteur_case": rack.hauteur_case,
                "largeur_case": rack.largeur_case,
                "profondeur_case": rack.profondeur_case,
                "nb_cases": rack.nb_cases,
                "volume_case": rack.volume_case,
                "charge_max_case": rack.charge_max_case,
            }), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/racks/<num_rack>', methods=['DELETE'])
    @login_required
    def rack_delete(num_rack):
        try:
            delete_rack(num_rack=num_rack, repo=repo)
            return jsonify({"message": "Rack supprimé avec succès."}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/racks/by-couloir/<int:num_couloir>', methods=['GET'])
    @login_required
    def rack_by_couloir(num_couloir):
        try:
            results = get_racks_by_couloir(num_couloir=num_couloir, repo=repo)
            return jsonify([
                {
                    "num_rack": r.num_rack,
                    "num_couloir": r.num_couloir,
                    "num_rack_dans_couloir": r.num_rack_dans_couloir,
                    "nb_rangee": r.nb_rangee,
                    "nb_niveau": r.nb_niveau,
                    "charge_max": r.charge_max,
                    "hauteur_case": r.hauteur_case,
                    "largeur_case": r.largeur_case,
                    "profondeur_case": r.profondeur_case,
                    "nb_cases": r.nb_cases,
                    "volume_case": r.volume_case,
                    "charge_max_case": r.charge_max_case,
                }
                for r in results
            ]), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400
