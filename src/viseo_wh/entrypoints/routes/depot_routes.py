from .common import login_required


def create_depot_routes(app, repo):
    from flask import request, jsonify
    from viseo_wh.service_layer.depot import create_depot, get_depot, search_depots, update_depot, delete_depot

    @app.route('/depots', methods=['POST'])
    @login_required
    def depot_create():
        data = request.json or {}
        try:
            depot = create_depot(
                num_depot=data.get("num_depot", 0),
                nom_depot=data.get("nom_depot", ""),
                contenu_depot=data.get("contenu_depot", ""),
                usr=data.get("usr", ""),
                repo=repo,
            )
            return jsonify({
                "id": depot.id,
                "num_depot": depot.num_depot,
                "nom_depot": depot.nom_depot,
                "contenu_depot": depot.contenu_depot,
                "usr": depot.usr,
            }), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/depots/<int:num_depot>', methods=['GET'])
    @login_required
    def depot_get(num_depot):
        try:
            depot = get_depot(num_depot=num_depot, repo=repo)
            return jsonify({
                "id": depot.id,
                "num_depot": depot.num_depot,
                "nom_depot": depot.nom_depot,
                "contenu_depot": depot.contenu_depot,
                "usr": depot.usr,
            }), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 404

    @app.route('/depots', methods=['GET'])
    @login_required
    def depot_search():
        nom = request.args.get("nom")
        usr = request.args.get("usr")
        try:
            results = search_depots(nom=nom, usr=usr, repo=repo)
            return jsonify([
                {
                    "id": d.id,
                    "num_depot": d.num_depot,
                    "nom_depot": d.nom_depot,
                    "contenu_depot": d.contenu_depot,
                    "usr": d.usr,
                }
                for d in results
            ]), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/depots/<int:num_depot>', methods=['PUT'])
    @login_required
    def depot_update(num_depot):
        data = request.json or {}
        try:
            depot = update_depot(
                num_depot=num_depot,
                nom_depot=data.get("nom_depot"),
                contenu_depot=data.get("contenu_depot"),
                usr=data.get("usr"),
                repo=repo,
            )
            return jsonify({
                "id": depot.id,
                "num_depot": depot.num_depot,
                "nom_depot": depot.nom_depot,
                "contenu_depot": depot.contenu_depot,
                "usr": depot.usr,
            }), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/depots/<int:num_depot>', methods=['DELETE'])
    @login_required
    def depot_delete(num_depot):
        try:
            delete_depot(num_depot=num_depot, repo=repo)
            return jsonify({"message": "Dépôt supprimé avec succès."}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400
