from flask import Flask, request, jsonify  # type: ignore[reportMissingImports]
from flask_cors import CORS  # type: ignore[reportMissingImports]
from werkzeug.security import generate_password_hash, check_password_hash  # type: ignore[reportMissingImports]

from models import db, Restaurant, User, InventoryItem

app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ingredientor.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


@app.route("/")
def home():
    return jsonify({"message": "Ingredientor backend is running"})


@app.route("/api/register-restaurant", methods=["POST"])
def register_restaurant():
    data = request.json

    restaurant_name = data.get("restaurantName")
    name = data.get("name")
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not restaurant_name or not name or not username or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({"error": "Email already exists"}), 400

    restaurant = Restaurant(name=restaurant_name)
    db.session.add(restaurant)
    db.session.commit()

    owner = User(
        name=name,
        username=username,
        email=email,
        password=generate_password_hash(password),
        role="owner",
        restaurant_id=restaurant.id
    )

    db.session.add(owner)
    db.session.commit()

    return jsonify({"message": "Restaurant registered successfully"}), 201


@app.route("/api/login", methods=["POST"])
def login():
    data = request.json

    email = data.get("email")
    password = data.get("password")

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password, password):
        return jsonify({"error": "Invalid email or password"}), 401

    return jsonify({
        "message": "Login successful",
        "user": {
    "id": user.id,
    "name": user.name,
    "username": user.username,
    "email": user.email,
    "role": user.role,
    "restaurantId": user.restaurant_id,
    "restaurantName": user.restaurant.name
}
    })


@app.route("/api/employees/<int:restaurant_id>", methods=["GET"])
def get_employees(restaurant_id):
    users = User.query.filter_by(restaurant_id=restaurant_id).all()

    employee_list = []

    for user in users:
        employee_list.append({
            "id": user.id,
            "name": user.name,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "restaurantId": user.restaurant_id
        })

    return jsonify(employee_list)


@app.route("/api/employees", methods=["POST"])
def add_employee():
    data = request.json

    name = data.get("name")
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role")
    restaurant_id = data.get("restaurantId")

    if not name or not username or not email or not password or not role or not restaurant_id:
        return jsonify({"error": "All fields are required"}), 400

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({"error": "Email already exists"}), 400

    employee = User(
        name=name,
        username=username,
        email=email,
        password=generate_password_hash(password),
        role=role,
        restaurant_id=restaurant_id
    )

    db.session.add(employee)
    db.session.commit()

    return jsonify({"message": "Employee added successfully"}), 201


@app.route("/api/inventory/<int:restaurant_id>", methods=["GET"])
def get_inventory(restaurant_id):
    items = InventoryItem.query.filter_by(restaurant_id=restaurant_id).all()

    inventory = []

    for item in items:
        inventory.append({
            "id": item.id,
            "name": item.name,
            "inventoryOnHand": item.inventory_on_hand,
            "inventoryMax": item.inventory_max,
            "listType": item.list_type,
            "restaurantId": item.restaurant_id
        })

    return jsonify(inventory)


@app.route("/api/inventory", methods=["POST"])
def add_inventory_item():
    data = request.json

    item = InventoryItem(
        name=data.get("name"),
        inventory_on_hand=data.get("inventoryOnHand"),
        inventory_max=data.get("inventoryMax"),
        list_type=data.get("listType"),
        restaurant_id=data.get("restaurantId")
    )

    db.session.add(item)
    db.session.commit()

    return jsonify({"message": "Inventory item added successfully"}), 201


@app.route("/api/inventory/<int:item_id>", methods=["PUT"])
def update_inventory_item(item_id):
    data = request.json

    item = InventoryItem.query.get_or_404(item_id)

    if "name" in data:
        item.name = data["name"]

    if "inventoryOnHand" in data:
        item.inventory_on_hand = data["inventoryOnHand"]

    if "inventoryMax" in data:
        item.inventory_max = data["inventoryMax"]

    db.session.commit()

    return jsonify({"message": "Inventory item updated successfully"})


@app.route("/api/inventory/<int:item_id>", methods=["DELETE"])
def delete_inventory_item(item_id):
    item = InventoryItem.query.get_or_404(item_id)

    db.session.delete(item)
    db.session.commit()

    return jsonify({"message": "Inventory item deleted successfully"})


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)
