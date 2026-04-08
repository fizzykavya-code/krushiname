from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
from mysql.connector import Error
import os
import mimetypes

# Register MIME types for Windows
mimetypes.add_type('text/css', '.css')
mimetypes.add_type('application/javascript', '.js')

# Fix pathing issues for static and templates
base_dir = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, 
            static_folder=os.path.join(base_dir, 'static'),
            template_folder=os.path.join(base_dir, 'templates'))
app.secret_key = 'krushi_byapar_secret'

# MySQL Configuration - User should update these
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Update with MySQL password
    'database': 'krushi_byapar'
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**db_config)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

# --- Routes ---

@app.route('/')
def index():
    # Only redirect to home if splash is done (Handled in JS)
    return render_template('index.html')

@app.route('/home')
def home():
    # Categories are fixed as requested
    categories = ['fruits', 'vegetables', 'grains', 'spices']
    return render_template('home.html', categories=categories)

@app.route('/category/<cat_name>')
def category_view(cat_name):
    conn = get_db_connection()
    if not conn:
        return "Database Connection Failed", 500
    
    cursor = conn.cursor(dictionary=True)
    # Get products for this category
    query = """
    SELECT p.*, u.username as farmer_name 
    FROM products p 
    JOIN categories c ON p.category_id = c.id 
    JOIN users u ON p.farmer_id = u.id 
    WHERE c.name = %s
    """
    cursor.execute(query, (cat_name,))
    products = cursor.fetchall()
    
    # Simple subcategory filter if any (e.g., Apple)
    subcat = request.args.get('subcat')
    if subcat:
        products = [p for p in products if subcat.lower() in p['name'].lower()]

    conn.close()
    return render_template('category.html', category=cat_name, products=products)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        if not conn: return "DB Fail", 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            if user['role'] == 'farmer':
                return redirect(url_for('farmer_dashboard'))
            else:
                return redirect(url_for('retailer_dashboard'))
        else:
            flash('Invalid Credentials', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/farmer/dashboard', methods=['GET', 'POST'])
def farmer_dashboard():
    if 'user_id' not in session or session['role'] != 'farmer':
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    if not conn: return "DB Fail", 500
    cursor = conn.cursor(dictionary=True)
    
    if request.method == 'POST':
        # Add a new product
        name = request.form['name']
        category_name = request.form['category']
        price = request.form['price']
        unit = request.form['unit']
        
        # Get category id
        cursor.execute("SELECT id FROM categories WHERE name = %s", (category_name,))
        cat = cursor.fetchone()
        if cat:
            cat_id = cat['id']
            query = "INSERT INTO products (name, category_id, farmer_id, price, unit) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(query, (name, cat_id, session['user_id'], price, unit))
            conn.commit()
            flash('Product listed successfully!', 'success')
            
    # List farmer's products
    cursor.execute("SELECT p.*, c.name as category_name FROM products p JOIN categories c ON p.category_id = c.id WHERE farmer_id = %s", (session['user_id'],))
    my_products = cursor.fetchall()
    
    # Get all retailers who ordered from this farmer
    query_retailers = """
    SELECT DISTINCT u.username, u.contact_info, o.status, o.order_date
    FROM users u 
    JOIN orders o ON u.id = o.retailer_id 
    JOIN products p ON o.product_id = p.id 
    WHERE p.farmer_id = %s
    """
    cursor.execute(query_retailers, (session['user_id'],))
    retailers = cursor.fetchall()
    
    conn.close()
    return render_template('farmer_dash.html', products=my_products, retailers=retailers)

@app.route('/retailer/dashboard')
def retailer_dashboard():
    if 'user_id' not in session or session['role'] != 'retailer':
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    if not conn: return "DB Fail", 500
    cursor = conn.cursor(dictionary=True)
    
    # Retailer tracking orders
    query = """
    SELECT o.*, p.name as product_name, u.username as farmer_name, u.contact_info as farmer_contact
    FROM orders o 
    JOIN products p ON o.product_id = p.id 
    JOIN users u ON p.farmer_id = u.id 
    WHERE o.retailer_id = %s
    """
    cursor.execute(query, (session['user_id'],))
    my_orders = cursor.fetchall()
    
    conn.close()
    return render_template('retailer_dash.html', orders=my_orders)

@app.route('/order/<int:product_id>', methods=['POST'])
def place_order(product_id):
    if 'user_id' not in session or session['role'] != 'retailer':
        return redirect(url_for('login'))
        
    try:
        qty = int(request.form.get('quantity', 1))
    except (ValueError, TypeError):
        qty = 1
    
    conn = get_db_connection()
    if not conn: 
        flash("Could not connect to database. Please ensure MySQL is running.", "danger")
        return redirect(url_for('home'))
        
    cursor = conn.cursor()
    cursor.execute("INSERT INTO orders (retailer_id, product_id, quantity) VALUES (%s, %s, %s)", (session['user_id'], product_id, qty))
    conn.commit()
    conn.close()
    flash('Order placed successfully!', 'success')
    return redirect(url_for('retailer_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
