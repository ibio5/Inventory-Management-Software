from flask_sqlalchemy import SQLAlchemy  # type: ignore[import]

db = SQLAlchemy()


class Restaurant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)

    users = db.relationship("User", backref="restaurant", lazy=True)
    inventory_items = db.relationship("InventoryItem", backref="restaurant", lazy=True)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    role = db.Column(db.String(30), nullable=False)
    restaurant_id = db.Column(db.Integer, db.ForeignKey("restaurant.id"), nullable=False)


class InventoryItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(120), nullable=False)
    inventory_on_hand = db.Column(db.Integer, nullable=False)
    inventory_max = db.Column(db.Integer, nullable=False)

    list_type = db.Column(db.String(30), nullable=False)

    restaurant_id = db.Column(db.Integer, db.ForeignKey("restaurant.id"), nullable=False)