from flask import Flask, request, jsonify
from flask_pymongo import PyMongo
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ---------------- CONFIG ----------------
app.config["MONGO_URI"] = "mongodb://localhost:27017/userdb"
app.config["JWT_SECRET_KEY"] = "super-secret-key"

mongo = PyMongo(app)
jwt = JWTManager(app)

users = mongo.db.users

# ---------------- REGISTER ----------------
@app.route("/register", methods=["POST"])
def register():
    data = request.json

    if users.find_one({"email": data["email"]}):
        return jsonify({"msg": "User already exists"}), 400

    users.insert_one({
        "name": data["name"],
        "email": data["email"],
        "password": generate_password_hash(data["password"]),
        "role": "user"   # default role
    })

    return jsonify({"msg": "Registration successful"}), 201


# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    user = users.find_one({"email": data["email"]})

    if not user or not check_password_hash(user["password"], data["password"]):
        return jsonify({"msg": "Invalid credentials"}), 401

    access_token = create_access_token(identity={
        "email": user["email"],
        "role": user["role"]
    })

    return jsonify({
        "msg": "Login successful",
        "token": access_token,
        "role": user["role"]
    }), 200


# ---------------- ADMIN PROTECTED ROUTE ----------------
@app.route("/admin/dashboard", methods=["GET"])
@jwt_required()
def admin_dashboard():
    current_user = get_jwt_identity()

    if current_user["role"] != "admin":
        return jsonify({"msg": "Admin access only"}), 403

    return jsonify({
        "msg": "Welcome Admin",
        "email": current_user["email"]
    }), 200


# ---------------- USER PROTECTED ROUTE ----------------
@app.route("/user/dashboard", methods=["GET"])
@jwt_required()
def user_dashboard():
    current_user = get_jwt_identity()

    if current_user["role"] != "user":
        return jsonify({"msg": "User access only"}), 403

    return jsonify({
        "msg": "Welcome User",
        "email": current_user["email"]
    }), 200


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True)

