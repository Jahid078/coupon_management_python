from flask import Flask, request, jsonify
from datetime import datetime
from coupon_store import CouponStore, seed_data

app = Flask(__name__)
store = CouponStore()
# load seed coupons and seed user
store.load_seed(seed_data)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status":"ok"}), 200

@app.route('/coupons', methods=['POST'])
def create_coupon():
    data = request.get_json()
    if not data or 'code' not in data:
        return jsonify({"error":"invalid coupon payload, 'code' required"}), 400
    try:
        store.create_coupon(data)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"message":"coupon created", "coupon": data}), 201

@app.route('/coupons', methods=['GET'])
def list_coupons():
    return jsonify(list(store.coupons.values())), 200

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")
    user = store.get_user_by_email(email)
    if user and user.get("password") == password:
        user_copy = dict(user)
        user_copy.pop("password", None)
        return jsonify({"message":"login success", "user": user_copy}), 200
    return jsonify({"error":"invalid credentials"}), 401

@app.route('/best-coupon', methods=['POST'])
def best_coupon():
    payload = request.get_json() or {}
    user = payload.get("user")
    cart = payload.get("cart")
    if not user or not cart:
        return jsonify({"error":"user and cart required"}), 400
    result = store.find_best_coupon(user, cart)
    if result is None:
        return jsonify({"coupon": None, "discount": 0}), 200
    return jsonify({"coupon": result["coupon"], "discount": result["discount"]}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
