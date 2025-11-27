from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql
import hashlib
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Database connection
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="ISHaan915",
        database="dbms_mini2",
        charset='utf8mb4'
    )

# Initialize database tables
def init_database():
    db = get_db_connection()
    cursor = db.cursor()
    
    try:
        # Drop tables in reverse dependency order
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("DROP TABLE IF EXISTS inventory_transactions")
        cursor.execute("DROP TABLE IF EXISTS inventory_items")
        cursor.execute("DROP TABLE IF EXISTS suppliers")
        cursor.execute("DROP TABLE IF EXISTS categories")
        cursor.execute("DROP TABLE IF EXISTS users")
        cursor.execute("DROP TABLE IF EXISTS order_items")
        cursor.execute("DROP TABLE IF EXISTS orders")
        cursor.execute("DROP TABLE IF EXISTS cart")
        cursor.execute("DROP TABLE IF EXISTS products")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        
        create_tables = [
            """
            CREATE TABLE users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                first_name VARCHAR(50),
                last_name VARCHAR(50),
                phone VARCHAR(20),
                address TEXT,
                role ENUM('admin', 'manager', 'employee') DEFAULT 'employee',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
            """,
            
            """
            CREATE TABLE categories (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            
            """
            CREATE TABLE suppliers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(200) NOT NULL,
                contact_person VARCHAR(100),
                email VARCHAR(100),
                phone VARCHAR(20),
                address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
            """,
            
            """
            CREATE TABLE inventory_items (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(200) NOT NULL,
                description TEXT,
                sku VARCHAR(100) UNIQUE NOT NULL,
                category_id INT,
                supplier_id INT,
                cost_price DECIMAL(10,2) NOT NULL,
                selling_price DECIMAL(10,2) NOT NULL,
                current_stock INT DEFAULT 0,
                min_stock_level INT DEFAULT 5,
                max_stock_level INT DEFAULT 100,
                image_url VARCHAR(500),
                location VARCHAR(100),
                status ENUM('active', 'inactive', 'discontinued') DEFAULT 'active',
                last_restocked_date DATE,
                expiry_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id),
                FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
            )
            """,
            
            """
            CREATE TABLE inventory_transactions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                item_id INT NOT NULL,
                user_id INT NOT NULL,
                transaction_type ENUM('stock_in', 'stock_out', 'adjustment', 'transfer') NOT NULL,
                quantity INT NOT NULL,
                unit_cost DECIMAL(10,2),
                total_cost DECIMAL(10,2),
                reason VARCHAR(255),
                notes TEXT,
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (item_id) REFERENCES inventory_items(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
            """
        ]
        
        for table_query in create_tables:
            cursor.execute(table_query)
        
        sample_data = [
            "INSERT INTO categories (id, name, description) VALUES (1, 'Electronics', 'Electronic devices and components')",
            "INSERT INTO categories (id, name, description) VALUES (2, 'Clothing', 'Apparel and accessories')",
            "INSERT INTO categories (id, name, description) VALUES (3, 'Books', 'Educational and reference materials')",
            "INSERT INTO categories (id, name, description) VALUES (4, 'Office Supplies', 'Office equipment and supplies')",
            
            "INSERT INTO suppliers (id, name, contact_person, email, phone, address) VALUES (1, 'TechSupply Co.', 'John Smith', 'john@techsupply.com', '555-0101', '123 Tech Street, City, State')",
            "INSERT INTO suppliers (id, name, contact_person, email, phone, address) VALUES (2, 'Fashion Forward', 'Sarah Johnson', 'sarah@fashionforward.com', '555-0102', '456 Fashion Ave, City, State')",
            "INSERT INTO suppliers (id, name, contact_person, email, phone, address) VALUES (3, 'Book Distributors', 'Mike Brown', 'mike@bookdist.com', '555-0103', '789 Library Lane, City, State')",
            
            "INSERT INTO inventory_items (id, name, description, sku, category_id, supplier_id, cost_price, selling_price, current_stock, min_stock_level, max_stock_level, location, last_restocked_date) VALUES (1, 'iPhone 15 Pro', 'Latest Apple smartphone with advanced features', 'IPH15P-001', 1, 1, 850.00, 999.99, 25, 5, 50, 'Warehouse A-1', '2024-01-15')",
            "INSERT INTO inventory_items (id, name, description, sku, category_id, supplier_id, cost_price, selling_price, current_stock, min_stock_level, max_stock_level, location, last_restocked_date) VALUES (2, 'Samsung Galaxy S24', 'Premium Android smartphone', 'SGS24-001', 1, 1, 750.00, 899.99, 15, 3, 30, 'Warehouse A-2', '2024-01-10')",
            "INSERT INTO inventory_items (id, name, description, sku, category_id, supplier_id, cost_price, selling_price, current_stock, min_stock_level, max_stock_level, location, last_restocked_date) VALUES (3, 'Nike Air Max 270', 'Comfortable running shoes', 'NAM270-001', 2, 2, 80.00, 129.99, 45, 10, 100, 'Warehouse B-1', '2024-01-12')",
            "INSERT INTO inventory_items (id, name, description, sku, category_id, supplier_id, cost_price, selling_price, current_stock, min_stock_level, max_stock_level, location, last_restocked_date) VALUES (4, 'Database Systems Book', 'Comprehensive guide to database management', 'DBBOOK-001', 3, 3, 45.00, 89.99, 12, 5, 50, 'Office C-1', '2024-01-08')",
            "INSERT INTO inventory_items (id, name, description, sku, category_id, supplier_id, cost_price, selling_price, current_stock, min_stock_level, max_stock_level, location, last_restocked_date) VALUES (5, 'Adjustable Laptop Stand', 'Aluminum laptop stand with adjustable height', 'LSTD-001', 4, 1, 25.00, 49.99, 35, 8, 75, 'Office C-2', '2024-01-14')",
            
            "INSERT INTO users (id, username, email, password, first_name, last_name, role) VALUES (1, 'admin', 'admin@inventory.com', 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f', 'Admin', 'User', 'admin')",
            "INSERT INTO users (id, username, email, password, first_name, last_name, role) VALUES (2, 'manager', 'manager@inventory.com', 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f', 'Manager', 'User', 'manager')"
        ]
        
        for data_query in sample_data:
            cursor.execute(data_query)
        
        db.commit()
        print("Database initialized successfully!")
        
    except Exception as e:
        print(f"Database initialization error: {e}")
        db.rollback()
    finally:
        cursor.close()
        db.close()

try:
    init_database()
except Exception as e:
    print(f"Database initialization failed: {e}")
    import traceback
    traceback.print_exc()

# --- Home route ---
@app.route('/')
def home():
    return jsonify({"message": "Deadstock Inventory Management System API"})

# Helper function to hash passwords
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- Authentication Routes ---
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    first_name = data.get('first_name', '')
    last_name = data.get('last_name', '')
    role = data.get('role', 'employee')
    
    if not username or not email or not password:
        return jsonify({"status": "error", "message": "Missing required fields"}), 400
    
    db = get_db_connection()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    try:
        # Check if user already exists
        cursor.execute("SELECT * FROM users WHERE username=%s OR email=%s", (username, email))
        existing_user = cursor.fetchone()
        
        if existing_user:
            return jsonify({"status": "error", "message": "Username or email already exists"}), 400
        
        # Create new user
        hashed_password = hash_password(password)
        cursor.execute(
            "INSERT INTO users (username, email, password, first_name, last_name, role) VALUES (%s, %s, %s, %s, %s, %s)",
            (username, email, hashed_password, first_name, last_name, role)
        )
        db.commit()
        
        return jsonify({"status": "success", "message": "User registered successfully"})
    
    except Exception as e:
        db.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close()
        db.close()

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"status": "error", "message": "Username and password required"}), 400

    db = get_db_connection()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    try:
        hashed_password = hash_password(password)
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, hashed_password))
        user = cursor.fetchone()

        if user:
            # Remove password from response
            user_info = {k: v for k, v in user.items() if k != 'password'}
            return jsonify({"status": "success", "user": user_info})
        else:
            return jsonify({"status": "error", "message": "Invalid credentials"}), 401
    finally:
        cursor.close()
        db.close()

# --- Inventory Item Routes ---
@app.route('/inventory', methods=['GET'])
def get_inventory_items():
    db = get_db_connection()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    try:
        # Get query parameters
        category_id = request.args.get('category_id')
        search = request.args.get('search')
        status = request.args.get('status')
        sort_by = request.args.get('sort_by', 'name')
        sort_order = request.args.get('sort_order', 'ASC')
        
        # Build query
        query = """
            SELECT i.*, c.name as category_name, s.name as supplier_name 
            FROM inventory_items i 
            LEFT JOIN categories c ON i.category_id = c.id 
            LEFT JOIN suppliers s ON i.supplier_id = s.id
            WHERE 1=1
        """
        params = []
        
        if category_id:
            query += " AND i.category_id = %s"
            params.append(category_id)
        
        if status:
            query += " AND i.status = %s"
            params.append(status)
        
        if search:
            query += " AND (i.name LIKE %s OR i.description LIKE %s OR i.sku LIKE %s)"
            params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
        
        query += f" ORDER BY i.{sort_by} {sort_order}"
        
        cursor.execute(query, params)
        items = cursor.fetchall()
        
        return jsonify(items)
    finally:
        cursor.close()
        db.close()

@app.route('/inventory/<int:item_id>', methods=['GET'])
def get_inventory_item(item_id):
    db = get_db_connection()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    try:
        cursor.execute("""
            SELECT i.*, c.name as category_name, s.name as supplier_name 
            FROM inventory_items i 
            LEFT JOIN categories c ON i.category_id = c.id 
            LEFT JOIN suppliers s ON i.supplier_id = s.id
            WHERE i.id = %s
        """, (item_id,))
        item = cursor.fetchone()
        
        if item:
            return jsonify(item)
        else:
            return jsonify({"error": "Inventory item not found"}), 404
    finally:
        cursor.close()
        db.close()

@app.route('/inventory', methods=['POST'])
def add_inventory_item():
    data = request.get_json()
    
    required_fields = ['name', 'sku', 'cost_price', 'selling_price', 'category_id', 'supplier_id']
    for field in required_fields:
        if not data.get(field):
            return jsonify({"status": "error", "message": f"Missing required field: {field}"}), 400
    
    db = get_db_connection()
    cursor = db.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO inventory_items (name, description, sku, category_id, supplier_id, 
                                       cost_price, selling_price, current_stock, min_stock_level, 
                                       max_stock_level, location, status, last_restocked_date, expiry_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            data['name'], data.get('description', ''), data['sku'], data['category_id'],
            data['supplier_id'], data['cost_price'], data['selling_price'], 
            data.get('current_stock', 0), data.get('min_stock_level', 5),
            data.get('max_stock_level', 100), data.get('location', ''), 
            data.get('status', 'active'), data.get('last_restocked_date'), 
            data.get('expiry_date')
        ))
        
        db.commit()
        return jsonify({"status": "success", "message": "Inventory item added successfully", "id": cursor.lastrowid})
    except Exception as e:
        db.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close()
        db.close()

@app.route('/inventory/<int:item_id>', methods=['PUT'])
def update_inventory_item(item_id):
    data = request.get_json()
    
    db = get_db_connection()
    cursor = db.cursor()
    
    try:
        # Build update query dynamically
        update_fields = []
        params = []
        
        for field in ['name', 'description', 'sku', 'category_id', 'supplier_id', 
                     'cost_price', 'selling_price', 'current_stock', 'min_stock_level', 
                     'max_stock_level', 'location', 'status', 'last_restocked_date', 'expiry_date']:
            if field in data:
                update_fields.append(f"{field} = %s")
                params.append(data[field])
        
        if not update_fields:
            return jsonify({"status": "error", "message": "No fields to update"}), 400
        
        params.append(item_id)
        query = f"UPDATE inventory_items SET {', '.join(update_fields)} WHERE id = %s"
        
        cursor.execute(query, params)
        db.commit()
        
        return jsonify({"status": "success", "message": "Inventory item updated successfully"})
    except Exception as e:
        db.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close()
        db.close()

@app.route('/inventory/<int:item_id>', methods=['DELETE'])
def delete_inventory_item(item_id):
    db = get_db_connection()
    cursor = db.cursor()
    
    try:
        cursor.execute("UPDATE inventory_items SET status = 'inactive' WHERE id = %s", (item_id,))
        db.commit()
        
        if cursor.rowcount > 0:
            return jsonify({"status": "success", "message": "Inventory item deactivated"})
        else:
            return jsonify({"status": "error", "message": "Item not found"}), 404
    except Exception as e:
        db.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close()
        db.close()

# --- Category Routes ---
@app.route('/categories', methods=['GET'])
def get_categories():
    db = get_db_connection()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    try:
        cursor.execute("SELECT * FROM categories ORDER BY name")
        categories = cursor.fetchall()
        return jsonify(categories)
    finally:
        cursor.close()
        db.close()

# --- Supplier Routes ---
@app.route('/suppliers', methods=['GET'])
def get_suppliers():
    db = get_db_connection()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    try:
        cursor.execute("SELECT * FROM suppliers ORDER BY name")
        suppliers = cursor.fetchall()
        return jsonify(suppliers)
    finally:
        cursor.close()
        db.close()

@app.route('/suppliers', methods=['POST'])
def add_supplier():
    data = request.get_json()
    
    if not data.get('name'):
        return jsonify({"status": "error", "message": "Supplier name is required"}), 400
    
    db = get_db_connection()
    cursor = db.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO suppliers (name, contact_person, email, phone, address)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            data['name'], data.get('contact_person', ''), data.get('email', ''),
            data.get('phone', ''), data.get('address', '')
        ))
        
        db.commit()
        return jsonify({"status": "success", "message": "Supplier added successfully", "id": cursor.lastrowid})
    except Exception as e:
        db.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close()
        db.close()

# --- Inventory Transaction Routes ---
@app.route('/transactions', methods=['GET'])
def get_transactions():
    db = get_db_connection()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    try:
        item_id = request.args.get('item_id')
        user_id = request.args.get('user_id')
        transaction_type = request.args.get('transaction_type')
        
        query = """
            SELECT t.*, i.name as item_name, i.sku, u.username as user_name
            FROM inventory_transactions t
            JOIN inventory_items i ON t.item_id = i.id
            JOIN users u ON t.user_id = u.id
            WHERE 1=1
        """
        params = []
        
        if item_id:
            query += " AND t.item_id = %s"
            params.append(item_id)
        
        if user_id:
            query += " AND t.user_id = %s"
            params.append(user_id)
        
        if transaction_type:
            query += " AND t.transaction_type = %s"
            params.append(transaction_type)
        
        query += " ORDER BY t.transaction_date DESC"
        
        cursor.execute(query, params)
        transactions = cursor.fetchall()
        return jsonify(transactions)
    finally:
        cursor.close()
        db.close()

@app.route('/transactions', methods=['POST'])
def create_transaction():
    data = request.get_json()
    
    required_fields = ['item_id', 'user_id', 'transaction_type', 'quantity']
    for field in required_fields:
        if not data.get(field):
            return jsonify({"status": "error", "message": f"Missing required field: {field}"}), 400
    
    db = get_db_connection()
    cursor = db.cursor()
    
    try:
        # Start transaction
        db.begin()
        
        # Get current stock
        cursor.execute("SELECT current_stock FROM inventory_items WHERE id = %s", (data['item_id'],))
        result = cursor.fetchone()
        
        if not result:
            return jsonify({"status": "error", "message": "Item not found"}), 404
        
        current_stock = result[0]
        new_stock = current_stock
        
        # Calculate new stock based on transaction type
        if data['transaction_type'] == 'stock_in':
            new_stock = current_stock + data['quantity']
        elif data['transaction_type'] == 'stock_out':
            new_stock = current_stock - data['quantity']
            if new_stock < 0:
                return jsonify({"status": "error", "message": "Insufficient stock"}), 400
        elif data['transaction_type'] == 'adjustment':
            new_stock = data['quantity']
        
        # Create transaction record
        cursor.execute("""
            INSERT INTO inventory_transactions (item_id, user_id, transaction_type, quantity, 
                                             unit_cost, total_cost, reason, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            data['item_id'], data['user_id'], data['transaction_type'], data['quantity'],
            data.get('unit_cost'), data.get('total_cost'), data.get('reason', ''),
            data.get('notes', '')
        ))
        
        # Update inventory stock
        cursor.execute("""
            UPDATE inventory_items 
            SET current_stock = %s, 
                last_restocked_date = CASE WHEN %s = 'stock_in' THEN CURDATE() ELSE last_restocked_date END
            WHERE id = %s
        """, (new_stock, data['transaction_type'], data['item_id']))
        
        db.commit()
        return jsonify({"status": "success", "message": "Transaction recorded successfully"})
        
    except Exception as e:
        db.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close()
        db.close()

# --- Dashboard/Reports Routes ---
@app.route('/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    db = get_db_connection()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    try:
        # Total items
        cursor.execute("SELECT COUNT(*) as total_items FROM inventory_items WHERE status = 'active'")
        total_items = cursor.fetchone()['total_items']
        
        # Low stock items
        cursor.execute("""
            SELECT COUNT(*) as low_stock_items 
            FROM inventory_items 
            WHERE status = 'active' AND current_stock <= min_stock_level
        """)
        low_stock_items = cursor.fetchone()['low_stock_items']
        
        # Total inventory value
        cursor.execute("""
            SELECT SUM(current_stock * cost_price) as total_value 
            FROM inventory_items 
            WHERE status = 'active'
        """)
        result = cursor.fetchone()
        total_value = result['total_value'] if result['total_value'] else 0
        
        # Recent transactions
        cursor.execute("""
            SELECT t.*, i.name as item_name, u.username as user_name
            FROM inventory_transactions t
            JOIN inventory_items i ON t.item_id = i.id
            JOIN users u ON t.user_id = u.id
            ORDER BY t.transaction_date DESC
            LIMIT 10
        """)
        recent_transactions = cursor.fetchall()
        
        return jsonify({
            "total_items": total_items,
            "low_stock_items": low_stock_items,
            "total_value": float(total_value),
            "recent_transactions": recent_transactions
        })
    finally:
        cursor.close()
        db.close()

@app.route('/reports/low-stock', methods=['GET'])
def get_low_stock_report():
    db = get_db_connection()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    try:
        cursor.execute("""
            SELECT i.*, c.name as category_name, s.name as supplier_name
            FROM inventory_items i
            LEFT JOIN categories c ON i.category_id = c.id
            LEFT JOIN suppliers s ON i.supplier_id = s.id
            WHERE i.status = 'active' AND i.current_stock <= i.min_stock_level
            ORDER BY (i.current_stock - i.min_stock_level) ASC
        """)
        low_stock_items = cursor.fetchall()
        return jsonify(low_stock_items)
    finally:
        cursor.close()
        db.close()

# --- User Profile Routes ---
@app.route('/profile/<int:user_id>', methods=['GET'])
def get_profile(user_id):
    db = get_db_connection()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    try:
        cursor.execute("SELECT id, username, email, first_name, last_name, phone, address FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        
        if user:
            return jsonify(user)
        else:
            return jsonify({"error": "User not found"}), 404
    finally:
        cursor.close()
        db.close()

@app.route('/profile/<int:user_id>', methods=['PUT'])
def update_profile(user_id):
    data = request.get_json()
    
    db = get_db_connection()
    cursor = db.cursor()
    
    try:
        # Build update query dynamically
        update_fields = []
        params = []
        
        for field in ['first_name', 'last_name', 'phone', 'address']:
            if field in data:
                update_fields.append(f"{field} = %s")
                params.append(data[field])
        
        if not update_fields:
            return jsonify({"status": "error", "message": "No fields to update"}), 400
        
        params.append(user_id)
        query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = %s"
        
        cursor.execute(query, params)
        db.commit()
        
        return jsonify({"status": "success", "message": "Profile updated"})
    except Exception as e:
        db.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close()
        db.close()

if __name__ == '__main__':
    app.run(debug=True, port=5001)
