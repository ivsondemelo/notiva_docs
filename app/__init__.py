import os
from flask import Flask
from app.extensions import db, login_manager


def criar_app():

    app = Flask(__name__)

    os.makedirs(app.instance_path, exist_ok=True)

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "chave-temporaria-apenas-para-desenvolvimento")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///notiva_docs.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    login_manager.init_app(app)

    from app.models import Usuario

    @login_manager.user_loader
    def carregar_usuario(usuario_id):
        return db.session.get(Usuario, int(usuario_id))

    from app.routes.cadastros import cadastros
    from app.routes.auth import auth
    from app.routes.orcamentos import orcamentos

    app.register_blueprint(cadastros)
    app.register_blueprint(auth)
    app.register_blueprint(orcamentos)

    @app.route("/")
    def inicio():
        from flask import render_template
        return render_template("inicio.html")
    
    return app