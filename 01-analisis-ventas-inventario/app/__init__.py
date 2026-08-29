from flask import Flask

from app.config import Config
from app.extensions import db


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    from app.routes import ciudades, clientes, configuracion, dashboard, productos, ventas
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(productos.bp)
    app.register_blueprint(ciudades.bp)
    app.register_blueprint(clientes.bp)
    app.register_blueprint(ventas.bp)
    app.register_blueprint(configuracion.bp)

    with app.app_context():
        db.create_all()
        from app.seed import seed_if_empty
        seed_if_empty()

    return app
