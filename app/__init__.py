from flask import Flask
from .config import Config
from .extensions import db, migrate, jwt
from flask_cors import CORS

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)  # Add this line

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    from .models import User, PurchaseOrder, OrderItem, Invoice, Delivery

    from .routes.auth import auth_bp
    from .routes.orders import orders_bp
    from .routes.invoices import invoices_bp
    from .routes.delivery import delivery_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(orders_bp, url_prefix='/api/orders')
    app.register_blueprint(invoices_bp, url_prefix='/api/invoices')
    app.register_blueprint(delivery_bp, url_prefix='/api/delivery')

    return app