from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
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

# --- Mock Database (In-Memory) ---
# This replaced SQL queries for a zero-database setup.
USERS = [
    {"id": 1, "username": "farmer1", "password": "pass123", "role": "farmer", "contact_info": "Address: Ward 5, Green Hill, +91-1234567890"},
    {"id": 2, "username": "farmer2", "password": "pass123", "role": "farmer", "contact_info": "Address: Sunaulo Basti, +91-9876543210"},
    {"id": 3, "username": "retailer1", "password": "pass123", "role": "retailer", "contact_info": "Shop: Bazzar Line, Kathmandu"}
]

CATEGORIES = ["fruits", "vegetables", "grains", "spices"]

PRODUCTS = [
    {"id": 1, "name": "Green Apples", "category": "fruits", "farmer_id": 1, "price": 5.00, "unit": "piece"},
    {"id": 2, "name": "Red Apples", "category": "fruits", "farmer_id": 1, "price": 6.00, "unit": "piece"},
    {"id": 3, "name": "Brown Rice", "category": "grains", "farmer_id": 1, "price": 45.00, "unit": "kg"},
    {"id": 4, "name": "Black Pepper", "category": "spices", "farmer_id": 1, "price": 120.00, "unit": "100g"},
    {"id": 5, "name": "Fresh Broccoli", "category": "vegetables", "farmer_id": 2, "price": 12.00, "unit": "piece"}
]

ORDERS = []

# --- Helper Functions ---
def get_user_by_id(uid):
    return next((u for u in USERS if u['id'] == uid), None)

# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/home')
def home():
    return render_template('home.html', categories=CATEGORIES)

@app.route('/category/<cat_name>')
def category_view(cat_name):
    # Filter products by category
    category_products = [p for p in PRODUCTS if p['category'] == cat_name]
    
    # Add farmer name to product dicts for display
    for p in category_products:
        farmer = get_user_by_id(p['farmer_id'])
        p['farmer_name'] = farmer['username'] if farmer else "Unknown"
    
    # Simple subcategory filter (e.g., Apple)
    subcat = request.args.get('subcat')
    if subcat:
        category_products = [p for p in category_products if subcat.lower() in p['name'].lower()]

    return render_template('category.html', category=cat_name, products=category_products)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = next((u for u in USERS if u['username'] == username and u['password'] == password), None)
        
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
        
    if request.method == 'POST':
        # Add a new product to list
        new_prod = {
            "id": len(PRODUCTS) + 1,
            "name": request.form['name'],
            "category": request.form['category'],
            "farmer_id": session['user_id'],
            "price": float(request.form['price']),
            "unit": request.form['unit']
        }
        PRODUCTS.append(new_prod)
        flash('Product listed successfully!', 'success')
            
    # List farmer's products
    my_products = [p for p in PRODUCTS if p['farmer_id'] == session['user_id']]
    # Add category name for display consistency
    for p in my_products:
        p['category_name'] = p['category']
    
    # Get all retailers who ordered from this farmer
    relevant_orders = []
    farmer_product_ids = [p['id'] for p in my_products]
    
    for o in ORDERS:
        if o['product_id'] in farmer_product_ids:
            retailer = get_user_by_id(o['retailer_id'])
            relevant_orders.append({
                "username": retailer['username'] if retailer else "Unknown",
                "contact_info": retailer['contact_info'] if retailer else "N/A",
                "status": o['status'],
                "order_date": "Recently"
            })
    
    return render_template('farmer_dash.html', products=my_products, retailers=relevant_orders)

@app.route('/retailer/dashboard')
def retailer_dashboard():
    if 'user_id' not in session or session['role'] != 'retailer':
        return redirect(url_for('login'))
        
    # Retailer tracking orders
    my_orders = []
    for o in ORDERS:
        if o['retailer_id'] == session['user_id']:
            product = next((p for p in PRODUCTS if p['id'] == o['product_id']), None)
            farmer = get_user_by_id(product['farmer_id']) if product else None
            
            my_orders.append({
                "product_name": product['name'] if product else "Unknown",
                "farmer_name": farmer['username'] if farmer else "Unknown",
                "farmer_contact": farmer['contact_info'] if farmer else "N/A",
                "quantity": o['quantity'],
                "status": o['status'],
                "order_date": "Recently"
            })
    
    return render_template('retailer_dash.html', orders=my_orders)

@app.route('/order/<int:product_id>', methods=['POST'])
def place_order(product_id):
    if 'user_id' not in session or session['role'] != 'retailer':
        return redirect(url_for('login'))
        
    try:
        qty = int(request.form.get('quantity', 1))
    except (ValueError, TypeError):
        qty = 1
    
    # Create mock order
    new_order = {
        "id": len(ORDERS) + 1,
        "retailer_id": session['user_id'],
        "product_id": product_id,
        "quantity": qty,
        "status": "pending"
    }
    ORDERS.append(new_order)
    
    flash('Order placed successfully!', 'success')
    return redirect(url_for('retailer_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
