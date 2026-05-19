import os
from flask import Flask, request
from flask_cors import CORS
from dotenv import load_dotenv

from viseo_wh.adapters import OdooRepository
from viseo_wh.entrypoints.routes import (
    create_login_route,
    create_login_pin_route,
    create_refresh_route,
    create_logout_route,
    create_me_route,
    create_depot_routes,
    create_couloir_routes,
    create_rack_routes,
    create_emplacement_routes,
    create_product_routes,
)

load_dotenv()

ALLOWED_ORIGINS = ['http://localhost:3000', 'http://127.0.0.1:3000', 'http://10.68.38.9:3000']


def create_app(repo=None):
    app = Flask(__name__)
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "default-secret-key")
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SECURE"] = False
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    if repo is None:
        repo = OdooRepository()

    create_login_route(app, repo)
    create_login_pin_route(app, repo)
    create_refresh_route(app, repo)
    create_logout_route(app, repo)
    create_me_route(app, repo)
    create_depot_routes(app, repo)
    create_couloir_routes(app, repo)
    create_rack_routes(app, repo)
    create_emplacement_routes(app, repo)
    create_product_routes(app, repo)

    CORS(app, supports_credentials=True, origins=ALLOWED_ORIGINS)

    @app.after_request
    def add_cors_headers(response):
        origin = request.headers.get('Origin', '')
        if origin in ALLOWED_ORIGINS:
            response.headers['Access-Control-Allow-Origin'] = origin
            response.headers['Access-Control-Allow-Credentials'] = 'true'
            response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
            response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        return response

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
