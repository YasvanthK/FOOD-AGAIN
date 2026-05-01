from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# ---------------- DATABASE CONNECTION ----------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="KY2007",
    database="foodagain"
)
cursor = db.cursor(dictionary=True)

# ---------------- FRONTEND ROUTES ----------------
@app.route('/res_home')
def res_home():
    if 'res_id' not in session:
        return redirect(url_for('res_login_page'))
    return render_template('res_home.html', res_name=session.get('res_name'))

@app.route('/')
def index():
    return redirect(url_for('select_role_page'))

@app.route('/select_role')
def select_role_page():
    return render_template('select_role.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/res_login')
def res_login_page():
    return render_template('res_login.html')

@app.route('/res_register')
def res_register_page():
    return render_template('res_register.html')

# ---------------- Restaurant Home Page ----------------
@app.route('/res_home')
def res_home_page():
    if 'restaurant_id' not in session:
        return redirect(url_for('res_login_page'))

    restaurant_id = session['restaurant_id']
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            o.id AS order_id,
            u.name AS customer_name,
            f.food_name AS item_name,
            o.quantity,
            o.status,
            o.total_price,
            o.created_at
        FROM orders o
        JOIN users u ON o.user_id = u.id
        JOIN food f ON o.food_id = f.id
        WHERE o.restaurant_id = %s
        ORDER BY o.created_at DESC
    """, (restaurant_id,))

    orders = cursor.fetchall()
    cursor.close()

    return render_template('res_home.html', orders=orders)

# ---------------- HOME PAGE ----------------
@app.route('/home')
def home_page():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    cursor.execute("SELECT id, restaurant_name FROM restaurants")
    restaurants = cursor.fetchall()

    veg_items = [
        {"name": "Paneer Butter Masala", "image": "veg1.jpg", "price": 100},
        {"name": "Veg Briyani", "image": "veg2.jpg", "price": 120},
        {"name": "Mixed Veg Curry", "image": "veg3.jpg", "price": 130},
        {"name": "Chole Masala", "image": "veg4.jpg", "price": 150},
        {"name": "Veg Pulao", "image": "veg5.jpg", "price": 250},
        {"name": "Palak Panner", "image": "veg6.jpg", "price": 150},
        {"name": "Aloo Gobi", "image": "veg7.jpg", "price": 200},
        {"name": "Dal Tadka", "image": "veg8.jpg", "price": 180},
        {"name": "Veg Sandwich", "image": "veg9.jpeg", "price": 160},
        {"name": "Veg Pizza", "image": "veg10.webp", "price": 220},
        {"name": "Gobi Manchurian", "image": "veg11.jpg", "price": 180},
        {"name": "Mushroom Masala", "image": "veg12.jpg", "price": 200}
    ]

    nonveg_items = [
        {"name": "Chicken Biryani", "image": "nonveg1.jpg", "price": 250},
        {"name": "Mutton Biryani", "image": "nonveg2.jpg", "price": 350},
        {"name": "Chicken 65", "image": "nonveg3.jpg", "price": 200},
        {"name": "Butter Chicken", "image": "nonveg4.jpg", "price": 240},
        {"name": "Fish Curry", "image": "nonveg5.jpg", "price": 250},
        {"name": "Egg Curry", "image": "nonveg6.jpg", "price": 150},
        {"name": "Chicken Fry", "image": "nonveg7.jpg", "price": 300},
        {"name": "Mutton Curry", "image": "nonveg8.jpg", "price": 300},
        {"name": "Prawn Masala", "image": "nonveg9.jpg", "price": 220},
        {"name": "Tandoori Chicken", "image": "nonveg10.jpg", "price": 400},
        {"name": "Grilled Chicken", "image": "nonveg11.jpg", "price": 280},
        {"name": "Pepper Mutton Fry", "image": "nonveg12.webp", "price": 320}
    ]

    return render_template(
        'home.html',
        veg_items=veg_items,
        nonveg_items=nonveg_items,
        restaurants=restaurants,
        user_name=session.get('user_name')
    )

# ---------------- PLACE ORDER ----------------
@app.route('/place_order', methods=['POST'])
def place_order():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Login required'}), 401

    data = request.get_json()
    item_name = data.get('item_name')
    item_type = data.get('item_type')
    quantity = data.get('quantity')
    price = data.get('price')
    restaurant_id = data.get('restaurant_id')

    if not all([item_name, item_type, quantity, price, restaurant_id]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400

    try:
        total_price = float(price) * int(quantity)
        cursor.execute(
            "INSERT INTO orders (user_id, item_name, item_type, quantity, total_price, restaurant_id) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (session['user_id'], item_name, item_type, quantity, total_price, restaurant_id)
        )
        db.commit()


        return jsonify({'success': True, 'message': f'Order placed successfully for {item_name}!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
       

# ---------------- ORDERS PAGE ----------------
@app.route('/orders')
def orders_page():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    cursor.execute("""
        SELECT o.*, r.restaurant_name 
        FROM orders o 
        LEFT JOIN restaurants r ON o.restaurant_id = r.id 
        WHERE o.user_id = %s
    """, (session['user_id'],))
    orders = cursor.fetchall()
    return render_template('orders.html', orders=orders)

# ---------------- LIMITED OFFERS PAGE ----------------
@app.route('/limited_offer')
def limited_offer():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    try:
        cursor.execute("""
SELECT
o.id,
o.item_name,
o.item_type,
o.quantity,
o.total_price,
o.restaurant_id,  
r.restaurant_name
FROM orders o
LEFT JOIN restaurants r ON o.restaurant_id = r.id
LIMIT 10
""")

        limited_items = cursor.fetchall()

    except mysql.connector.Error as e:
        print("Database error:", e)
        limited_items = []

    return render_template('limited_offer.html', limited_items=limited_items)

@app.route('/place_cart_order', methods=['POST'])
def place_cart_order():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Login required'}), 401

    user_id = session['user_id']

    try:
        # Fetch all items in the user's cart
        cursor.execute("SELECT * FROM cart WHERE user_id=%s", (user_id,))
        cart_items = cursor.fetchall()

        if not cart_items:
            return jsonify({'success': False, 'message': 'Your cart is empty!'})

        # Place each cart item as an order
        for item in cart_items:
            total_price = float(item['price']) * int(item['quantity'])
            cursor.execute("""
                INSERT INTO orders (user_id, item_name, item_type, quantity, total_price, restaurant_id, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                user_id,
                item['item_name'],
                item['item_type'],
                item['quantity'],
                total_price,
                item['restaurant_id'],
                'pending'  # default status
            ))

        # Clear the cart after placing orders
        cursor.execute("DELETE FROM cart WHERE user_id=%s", (user_id,))
        db.commit()

        return jsonify({'success': True, 'message': 'All cart items have been placed as orders!'})
    
    except Exception as e:
        db.rollback()
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))

# ---------------- ✅ FIXED USER LOGIN API ----------------
@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cursor.fetchone()

    if user and check_password_hash(user['password'], password):
        session['user_id'] = user['id']
        session['user_name'] = user['name']
        return jsonify({'success': True, 'message': 'Login successful'})
    else:
        return jsonify({'success': False, 'message': 'Invalid email or password'})

# ---------------- REGISTER USER ----------------
@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json(silent=True) or request.form
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    phone_number = data.get('phone_number')

    if not all([name, email, password, phone_number]):
        return jsonify({'success': False, 'message': 'Please fill all fields'}), 400

    hashed_password = generate_password_hash(password)

    try:
        cursor.execute(
            "INSERT INTO users (name, email, password, phone_number) VALUES (%s, %s, %s, %s)",
            (name, email, hashed_password, phone_number)
        )
        db.commit()
        return jsonify({'success': True})
    except mysql.connector.IntegrityError:
        return jsonify({'success': False, 'message': 'Email already registered'}), 409

# ---------------- RESTAURANT LOGIN ----------------
@app.route('/api/res_login', methods=['POST'])
def api_res_login():
    data = request.get_json(silent=True) or request.form
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'success': False, 'message': 'Please fill all fields'}), 400

    cursor.execute("SELECT * FROM restaurants WHERE email=%s", (email,))
    restaurant = cursor.fetchone()

    if restaurant and check_password_hash(restaurant['password'], password):
        session['res_id'] = restaurant['id']
        session['res_name'] = restaurant['restaurant_name']
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

# ---------------- RESTAURANT REGISTER ----------------
@app.route('/api/res_register', methods=['POST'])
def api_res_register():
    data = request.get_json(silent=True) or request.form
    name = data.get('name')
    restaurant_name = data.get('restaurant_name')
    email = data.get('email')
    password = data.get('password')
    phone_number = data.get('phone_number')
    address = data.get('address')

    if not all([name, restaurant_name, email, password, phone_number, address]):
        return jsonify({'success': False, 'message': 'Please fill all fields'}), 400

    hashed_password = generate_password_hash(password)

    try:
        cursor.execute(
            "INSERT INTO restaurants (name, restaurant_name, email, password, phone_number, address) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (name, restaurant_name, email, hashed_password, phone_number, address)
        )
        db.commit()
        return jsonify({'success': True, 'message': 'Restaurant registered successfully!'})
    except mysql.connector.IntegrityError:
        return jsonify({'success': False, 'message': 'Email already registered'}), 409

# ---------------- CART ----------------
@app.route('/cart')
def cart_page():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    cursor.execute("""
        SELECT c.*, r.restaurant_name 
        FROM cart c 
        LEFT JOIN restaurants r ON c.restaurant_id = r.id 
        WHERE c.user_id = %s
    """, (session['user_id'],))
    cart_items = cursor.fetchall()

    return render_template('cart.html', cart_items=cart_items)

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Login required'})

    data = request.get_json()
    user_id = session['user_id']
    item_name = data.get('item_name')
    item_type = data.get('item_type')
    price = float(data.get('price'))
    quantity = int(data.get('quantity'))
    restaurant_id = int(data.get('restaurant_id'))

    cursor.execute("""
        INSERT INTO cart (user_id, item_name, item_type, price, quantity, restaurant_id)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (user_id, item_name, item_type, price, quantity, restaurant_id))
    db.commit()
    return jsonify({'success': True, 'message': f'{item_name} added to cart!'})

@app.route('/remove_from_cart', methods=['POST'])
def remove_from_cart():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Login required'})

    data = request.get_json()
    cart_id = data.get('id')

    if not cart_id:
        return jsonify({'success': False, 'message': 'Cart ID missing'})

    try:
        cursor.execute("DELETE FROM cart WHERE id=%s AND user_id=%s", (cart_id, session['user_id']))
        db.commit()
        return jsonify({'success': True, 'message': 'Item removed from cart!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ---------------- CANCEL ORDER ----------------
@app.route('/cancel_order', methods=['POST'])
def cancel_order():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Login required'}), 401

    data = request.get_json()
    order_id = data.get('id')

    if not order_id:
        return jsonify({'success': False, 'message': 'Order ID missing'}), 400

    try:
        cursor.execute("SELECT * FROM orders WHERE id=%s AND user_id=%s", (order_id, session['user_id']))
        order = cursor.fetchone()
        if not order:
            return jsonify({'success': False, 'message': 'Order not found'}), 404

        # Update status safely
        cursor.execute("UPDATE orders SET status=%s WHERE id=%s", ('cancelled', order_id))

        # Add to limited offers
        cursor.execute("""
            INSERT INTO limited_offer (item_name, item_type, quantity, total_price, restaurant_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            order['item_name'],
            order['item_type'],
            order['quantity'],
            order['total_price'],
            order['restaurant_id']
        ))

        db.commit()
        return jsonify({'success': True, 'message': 'Order cancelled and added to limited offers!'})
    except Exception as e:
        db.rollback()
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500




if __name__ == '__main__':
    app.run(debug=True)
