from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

db = pymysql.connect(
    host="localhost",
    user="root",
    password="yourpassword",
    database="dbms_mini"
)
cursor = db.cursor(pymysql.cursors.DictCursor)

# --- Home route ---
@app.route('/')
def home():
    return jsonify({"message": "Flask backend running!"})

# --- Login route ---
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()  # get JSON from frontend
    username = data.get('username')
    password = data.get('password')

    query = "SELECT * FROM users WHERE username=%s AND password=%s"
    cursor.execute(query, (username, password))
    user = cursor.fetchone()

    # For now, just a dummy check
    if user:
        return jsonify({"status": "success", "user": {"username": user["username"]}})
    else:
        return jsonify({"status": "fail", "message": "Invalid credentials"}), 401

# --- Products route ---
@app.route('/products', methods=['GET'])
def get_products():
    # Temporary dummy data
    products = [
        {"id": 1, "name": "Product 1", "price": 100},
        {"id": 2, "name": "Product 2", "price": 200},
    ]
    return jsonify(products)

# --- Product details route ---
@app.route('/products/<int:product_id>', methods=['GET'])
def product_details(product_id):
    # Temporary dummy data
    product = {"id": product_id, "name": f"Product {product_id}", "price": 100 * product_id}
    return jsonify(product)

if __name__ == '__main__':
    app.run(debug=True)
