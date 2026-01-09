from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_mysqldb import MySQL
import os
from PIL import Image
from werkzeug.utils import secure_filename
from ml_utils.face_recognition import compare_face
from ml_utils.qr_generator import generate_qr
from ml_utils.qr_verifier import compare_qr
import base64
from web3 import Web3
import json
# -------------------- App Configuration --------------------
app = Flask(__name__)
app.secret_key = 'supersecret123'

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'isa'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
mysql = MySQL(app)


# -------------------- Web3 / Ganache Configuration --------------------
ganache_url = "http://127.0.0.1:7545"
web3 = Web3(Web3.HTTPProvider(ganache_url))

if web3.is_connected():
    print("✅ Web3 connected to Ganache")
    web3.eth.default_account = web3.eth.accounts[0]
else:
    print("❌ Web3 failed to connect")

# Load smart contract (Optional)
try:
    with open('truffle/build/contracts/AuthLog.json') as f:
        contract_data = json.load(f)
        abi = contract_data['abi']
        contract_address = "0xd1389cE54BAEaA6b69B8310196A134DEAD3fF98d"  # Replace with real address
        auth_contract = web3.eth.contract(address=contract_address, abi=abi)
except Exception as e:
    print(f"❌ Error loading contract: {e}")
    auth_contract = None

# -------------------- Utilities --------------------
def convert_to_png(uploaded_file, output_path):
    try:
        image = Image.open(uploaded_file)
        image.save(output_path, format='PNG')
        return True
    except Exception as e:
        print(f"Error converting image: {e}")
        return False

# -------------------- Routes --------------------

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

# -------------------- Admin --------------------
@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s AND role='admin'", (username, password))
        admin = cur.fetchone()
        cur.close()

        if admin:
            session['admin'] = username
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid username or password.", "danger")
            # Debug tip (for dev only): Uncomment to see what's going wrong
            # print(f"Tried login: {username}/{password}")
    return render_template('admin_login.html')

@app.route('/admin-dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, username, role FROM users")
    users = cur.fetchall()
    cur.close()
    return render_template('admin_panel.html', users=users)

@app.route('/admin/add-user', methods=['GET', 'POST'])
def admin_add_user():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']

        face_image = ''
        qr_code_path = ''

        try:
            cur = mysql.connection.cursor()
            cur.execute("""
                INSERT INTO users (username, password, face_image, qr_code_path, role)
                VALUES (%s, %s, %s, %s, %s)
            """, (username, password, face_image, qr_code_path, role))
            mysql.connection.commit()
            cur.close()
            flash("✅ User added successfully!", "success")
            return redirect(url_for('admin_dashboard'))
        except Exception as e:
            flash(f"❌ Error adding user: {e}", "danger")

    return render_template('add_user.html')

@app.route('/admin/edit-user/<int:user_id>', methods=['GET', 'POST'])
def admin_edit_user(user_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        cur.execute("UPDATE users SET username=%s, password=%s, role=%s WHERE id=%s",
                    (username, password, role, user_id))
        mysql.connection.commit()
        cur.close()
        flash("User updated successfully!", "success")
        return redirect(url_for('admin_dashboard'))
    else:
        cur.execute("SELECT * FROM users WHERE id=%s", (user_id,))
        user = cur.fetchone()
        cur.close()
        return render_template('edit_user.html', user=user)


@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', user=session['username'])




@app.route('/admin/delete-user/<int:user_id>')
def admin_delete_user(user_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM users WHERE id=%s", (user_id,))
    mysql.connection.commit()
    cur.close()
    flash("User deleted!", "success")
    return redirect(url_for('admin_dashboard'))

# -------------------- Register --------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = 'user'

        # Upload and save face image
        face_file = request.files['face_image']
        if face_file and face_file.filename != '':
            face_filename = secure_filename(f"{username}_face.png")
            face_path = os.path.join(app.config['UPLOAD_FOLDER'], face_filename)
            face_file.save(face_path)
        else:
            flash("Face image is required", "danger")
            return redirect(url_for('register'))

        # Generate and save QR
        qr_filename = f"{username}_qr.png"
        qr_path = os.path.join(app.config['UPLOAD_FOLDER'], qr_filename)
        generate_qr(username, qr_path)

        try:
            cur = mysql.connection.cursor()
            cur.execute("""
                INSERT INTO users (username, password, face_image, qr_code_path, role)
                VALUES (%s, %s, %s, %s, %s)
            """, (username, password, face_path, qr_path, role))
            mysql.connection.commit()
            cur.close()
            flash("✅ Registration successful!", "success")
            return redirect(url_for('login'))
        except Exception as e:
            flash(f"❌ Error during registration: {e}", "danger")

    return render_template('register.html')

# -------------------- Login --------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s AND role='user'", (username, password))
        user = cur.fetchone()
        cur.close()

        if user:
            session['username'] = username
            session['user_data'] = {
                'face_path': user[3],
                'qr_path': user[4]
            }
            return redirect(url_for('face_auth'))
        else:
            flash("Invalid username or password.", "danger")

    return render_template('login.html')

# -------------------- Face Auth --------------------
@app.route('/face_auth', methods=['GET', 'POST'])
def face_auth():
    if request.method == 'POST':
        username = session.get('username')
        if not username:
            flash("Session expired. Please log in again.", "danger")
            return redirect(url_for('login'))

        face_data_url = request.form.get('face_data')

        if not face_data_url or not face_data_url.startswith('data:image'):
            flash("Invalid or missing face image data!", "danger")
            return redirect(url_for('face_auth'))

        try:
            encoded_data = face_data_url.split(',')[1]
            image_data = base64.b64decode(encoded_data)
            temp_face_path = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_face.png')
            with open(temp_face_path, 'wb') as f:
                f.write(image_data)
        except Exception as e:
            flash("Failed to decode and save face image.", "danger")
            return redirect(url_for('face_auth'))

        registered_face_path = session['user_data']['face_path']

        try:
            is_match = compare_face(temp_face_path, os.path.dirname(registered_face_path))
        except Exception as e:
            flash("Error during face comparison. Please try again.", "danger")
            return redirect(url_for('face_auth'))

        if is_match:
            flash("✅ Face authentication successful.", "success")
            return redirect(url_for('qr_auth'))
        else:
            flash("❌ Face authentication failed. Please try again.", "danger")

    return render_template('face_auth.html')

# -------------------- QR Auth --------------------
@app.route('/qr_auth', methods=['GET', 'POST'])
def qr_auth():
    if request.method == 'POST':
        qr_file = request.files['qr_code']
        qr_path = session['user_data']['qr_path']
        temp_qr = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_qr.png')
        convert_to_png(qr_file, temp_qr)

        if compare_qr(temp_qr, qr_path):
            flash("✅ QR verified! Proceeding to blockchain transaction...", "success")
            return redirect(url_for('transaction'))
        else:
            flash("QR code authentication failed!", "danger")

    return render_template('qr_auth.html')

# -------------------- Blockchain Transaction --------------------
@app.route('/transaction')
def transaction():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('transaction.html', user=session['username'])


@app.route('/log_on_chain', methods=['POST'])
def log_on_chain():
    username = session.get('username')
    if not username:
        return {"success": False, "msg": "Session expired"}, 401

    tx_hash = auth_contract.functions.logAuth(username).transact()
    receipt = web3.eth.wait_for_transaction_receipt(tx_hash)
    return {"success": True, "tx": receipt.transactionHash.hex()}

# -------------------- Logout --------------------
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('home'))

# -------------------- Run App --------------------
if __name__ == '__main__':
    app.run(debug=True)
