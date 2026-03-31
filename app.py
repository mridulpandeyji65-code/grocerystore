from flask import Flask, request, jsonify
from flask_mysqldb import MySQL
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
import bcrypt
import stripe
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Config
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'grocery_app'
app.config['JWT_SECRET_KEY'] = 'secret123'

mysql = MySQL(app)
jwt = JWTManager(app)

stripe.api_key = "YOUR_STRIPE_SECRET"

# ---------------- AUTH ---------------- #

@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    name = data['name']
    email = data['email']
    password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())

    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
        (name, email, password)
    )
    mysql.connection.commit()
    return jsonify({"msg": "User registered"})


@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data['email']
    password = data['password'].encode('utf-8')

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cur.fetchone()

    if user and bcrypt.checkpw(password, user[3].encode('utf-8')):
        token = create_access_token(identity={"id": user[0], "role": user[4]})
        return jsonify(token=token)

    return jsonify({"msg": "Invalid credentials"}), 401


# ---------------- PRODUCTS ---------------- #

@app.route('/products', methods=['GET'])
def get_products():
    search = request.args.get('search')
    category = request.args.get('category')

    cur = mysql.connection.cursor()

    query = "SELECT * FROM products WHERE 1=1"
    params = []

    if search:
        query += " AND name LIKE %s"
        params.append(f"%{search}%")

    if category:
        query += " AND category=%s"
        params.append(category)

    cur.execute(query, params)
    products = cur.fetchall()

    return jsonify(products)


# ---------------- ORDER ---------------- #

@app.route('/orders', methods=['POST'])
@jwt_required()
def place_order():
    user = get_jwt_identity()
    data = request.json

    cur = mysql.connection.cursor()

    cur.execute(
        "INSERT INTO orders (user_id, total, address) VALUES (%s, %s, %s)",
        (user['id'], data['total'], data['address'])
    )
    order_id = cur.lastrowid

    for item in data['items']:
        cur.execute(
            "INSERT INTO order_items (order_id, product_id, quantity) VALUES (%s, %s, %s)",
            (order_id, item['id'], item['quantity'])
        )

    mysql.connection.commit()

    return jsonify({"msg": "Order placed"})


@app.route('/my-orders', methods=['GET'])
@jwt_required()
def my_orders():
    user = get_jwt_identity()
    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM orders WHERE user_id=%s", (user['id'],))
    orders = cur.fetchall()

    return jsonify(orders)


# ---------------- ADMIN ---------------- #

@app.route('/admin/add-product', methods=['POST'])
@jwt_required()
def add_product():
    user = get_jwt_identity()
    if user['role'] != 'admin':
        return jsonify({"msg": "Unauthorized"}), 403

    data = request.json

    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO products (name, price, category) VALUES (%s, %s, %s)",
        (data['name'], data['price'], data['category'])
    )
    mysql.connection.commit()

    return jsonify({"msg": "Product added"})


@app.route('/admin/update-order/<int:id>', methods=['PUT'])
@jwt_required()
def update_order(id):
    user = get_jwt_identity()
    if user['role'] != 'admin':
        return jsonify({"msg": "Unauthorized"}), 403

    status = request.json['status']

    cur = mysql.connection.cursor()
    cur.execute("UPDATE orders SET status=%s WHERE id=%s", (status, id))
    mysql.connection.commit()

    return jsonify({"msg": "Updated"})


# ---------------- STRIPE ---------------- #

@app.route('/pay', methods=['POST'])
@jwt_required()
def pay():
    data = request.json

    intent = stripe.PaymentIntent.create(
        amount=int(data['amount'] * 100),
        currency='usd'
    )

    return jsonify({
        "clientSecret": intent.client_secret
    })


# ---------------- RUN ---------------- #

if __name__ == '__main__':
    app.run(debug=True)