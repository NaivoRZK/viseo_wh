from .common import login_required


def create_me_route(app, repo):
    from flask import request, jsonify

    @app.route('/me', methods=['GET'])
    @login_required
    def me():
        user = request.current_user
        return jsonify({
            "id": user["user_id"],
            "email": user["email"],
            "login": user["login"],
        }), 200
