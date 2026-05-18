from .common import clear_token_cookies


def create_logout_route(app, repo):
    from flask import jsonify, make_response

    @app.route('/logout', methods=['POST'])
    def logout():
        response = make_response(jsonify({"message": "D\u00e9connexion r\u00e9ussie"}), 200)
        clear_token_cookies(response)
        return response
