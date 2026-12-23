import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
import pymysql
import pymysql.cursors
import re
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_this_app'

# Config
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def get_db_connection():
    try:
        conn = pymysql.connect(
            user="root",
            password="admin1234",
            host="127.0.0.1",
            port=3306,
            database="dbms_assignment"
        )
        return conn
    except pymysql.Error as e:
        print(f"Error connecting to Database: {e}")
        return None

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('index'))
    return redirect(url_for('auth'))

@app.route('/auth')
def auth():
    return render_template('auth.html')

@app.route('/register', methods=['POST'])
def register():
    name = request.form['name']
    email = request.form['email']
    raw_password = request.form['password']
    
    # --- Gmail Validation Logic ---
    gmail_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(gmail_pattern, email) or '..' in email:
        flash("Invalid email format. Please enter a valid email address.", "error")
        return redirect(url_for('auth'))

    # --- Strong Password Validation Logic ---
    password_pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$'
    if not re.match(password_pattern, raw_password):
        flash("Password must be at least 8 characters long and include 1 uppercase, 1 lowercase, 1 number, and 1 special character.", "error")
        return redirect(url_for('auth'))
    # ----------------------------------------

    password = generate_password_hash(raw_password) # password hash

    conn = get_db_connection()
    if conn is None:
        flash("Database connection error.", "error")
        return redirect(url_for('auth'))

    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
        conn.commit()
        flash("Registration successful. Please login.", "success")
    except pymysql.IntegrityError:
        flash("Email already exists.", "error")
    except Exception as e:
        flash(f"An error occurred: {str(e)}", "error")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('auth'))

@app.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']

    conn = get_db_connection()
    if conn is None:
        flash("Database connection error.", "error")
        return redirect(url_for('auth'))

    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if user and check_password_hash(user['password'], password):
        session['user_id'] = user['id']
        session['user_name'] = user['name']
        session['role'] = user.get('role', 'user') 
        
        # Admin and SuperAdmin check and Allow
        if session['role'] in ['admin', 'super_admin']:
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('index'))
    else:
        flash("Invalid email or password", "error")
        return redirect(url_for('auth'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth'))

@app.route('/index')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth'))
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit():
    if 'user_id' not in session:
        return redirect(url_for('auth'))

    user_id = session['user_id']
    
    # Step 1: Personal Details
    name = request.form.get('name')
    email = request.form.get('email')

    # --- Strict Email Validation Logic ---
    if not email:
        flash("Email field is missing or empty.", "error")
        return redirect(url_for('index'))

    email_pattern = r'^[a-zA-Z0-9][a-zA-Z0-9.]{2,}@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(email_pattern, email) or '..' in email:
        flash("Invalid email format. Special characters are not allowed.", "error")
        return redirect(url_for('index'))
    # ------------------------------

    # Phone number with country code update
    country_code = request.form.get('country_code')
    phone_number = request.form.get('tel')
    tel = f"{country_code} {phone_number}"

    dob = request.form.get('dob')
    address = request.form.get('address')
    nationality = request.form.get('nationality')
    nid = request.form.get('nid')
    
    # Files
    nid_file = request.files.get('nid_file')
    profile_pic = request.files.get('profile_pic')
    
    nid_filename = secure_filename(nid_file.filename) if nid_file else ""
    profile_pic_filename = secure_filename(profile_pic.filename) if profile_pic else ""
    
    if nid_file:
        nid_file.save(os.path.join(app.config['UPLOAD_FOLDER'], nid_filename))
    if profile_pic:
        profile_pic.save(os.path.join(app.config['UPLOAD_FOLDER'], profile_pic_filename))

    # Step 2: Professional Profile
    experience = request.form.get('experience')
    pref_os = request.form.get('pref_os')
    
    primary_skill = request.form.get('primary_skill')
    # Custom skill update for 'others'
    if primary_skill == 'others':
        primary_skill = request.form.get('other_skill')
        
    job_type = request.form.get('job_type')
    relocate = "Yes" if request.form.get('relocate') else "No"

    # Step 3: Salary & Role
    desired_role = request.form.get('desired_role')
    salary_currency = request.form.get('salary_currency')
    expected_salary = request.form.get('expected_salary')
    payment_method = request.form.get('payment_method')
    start_date = request.form.get('start_date')

    # Step 4: Final Submission
    cover_letter = request.form.get('cover_letter')

    conn = get_db_connection()
    if conn is None:
        flash("Database error", "error")
        return redirect(url_for('index'))

    cursor = conn.cursor()
    try:
        conn.begin() 

        cursor.execute('''
            INSERT INTO personal_details (user_id, name, email, tel, dob, address, nationality, nid, nid_file_path, profile_pic_path)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (user_id, name, email, tel, dob, address, nationality, nid, nid_filename, profile_pic_filename))
        
        applicant_id = cursor.lastrowid

        cursor.execute('''
            INSERT INTO professional_profile (applicant_id, experience, pref_os, primary_skill, job_type, relocate)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (applicant_id, experience, pref_os, primary_skill, job_type, relocate))

        cursor.execute('''
            INSERT INTO salary_and_role (applicant_id, desired_role, salary_currency, expected_salary, payment_method, start_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (applicant_id, desired_role, salary_currency, expected_salary, payment_method, start_date))

        cursor.execute('''
            INSERT INTO final_submission (applicant_id, cover_letter)
            VALUES (%s, %s)
        ''', (applicant_id, cover_letter))

        conn.commit()
        flash("Application submitted successfully!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"An error occurred while submitting: {str(e)}", "error")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth'))

    user_id = session['user_id']
    
    conn = get_db_connection()
    if conn is None:
        flash("Database error", "error")
        return redirect(url_for('index'))

    cursor = conn.cursor(pymysql.cursors.DictCursor)
    
    query = '''
        SELECT p.id, p.name, s.desired_role, pr.experience, s.expected_salary, s.salary_currency, s.start_date
        FROM personal_details p
        LEFT JOIN professional_profile pr ON p.id = pr.applicant_id
        LEFT JOIN salary_and_role s ON p.id = s.applicant_id
        LEFT JOIN final_submission f ON p.id = f.applicant_id
        WHERE p.user_id = %s
    '''
    cursor.execute(query, (user_id,))
    applications = cursor.fetchall()
    
    cursor.close()
    conn.close()

    return render_template('dashboard.html', applications=applications)

# ==========================================
# ADMIN PANEL ROUTES & USER MANAGEMENT
# ==========================================


def is_admin():
    return 'user_id' in session and session.get('role') in ['admin', 'super_admin']

def is_super_admin():
    return 'user_id' in session and session.get('role') == 'super_admin'

@app.route('/admin_dashboard')
def admin_dashboard():
    if not is_admin():
        flash("Unauthorized access! Only admins can view this page.", "error")
        return redirect(url_for('index'))

    conn = get_db_connection()
    if conn is None:
        flash("Database error", "error")
        return redirect(url_for('index'))

    cursor = conn.cursor(pymysql.cursors.DictCursor)
    
    # 1. only for admin
    query = '''
        SELECT p.id as applicant_id, u.name as account_name, p.name as applicant_name, 
               p.email, s.desired_role, pr.experience, s.expected_salary, s.salary_currency
        FROM personal_details p
        JOIN users u ON p.user_id = u.id
        LEFT JOIN professional_profile pr ON p.id = pr.applicant_id
        LEFT JOIN salary_and_role s ON p.id = s.applicant_id
    '''
    cursor.execute(query)
    all_applications = cursor.fetchall()
    

    cursor.execute("SELECT COUNT(*) as total_users FROM users WHERE role='user'")
    total_users = cursor.fetchone()['total_users']
    
    cursor.execute("SELECT COUNT(*) as total_applications FROM personal_details")
    total_applications = cursor.fetchone()['total_applications']


    all_users_list = []
    if is_super_admin():
        cursor.execute("SELECT id, name, email, role FROM users")
        all_users_list = cursor.fetchall()
    
    cursor.close()
    conn.close()

    return render_template('admin/admin_dashboard.html', 
                           applications=all_applications, 
                           total_users=total_users, 
                           total_applications=total_applications,
                           all_users_list=all_users_list)

@app.route('/admin/view_application/<int:applicant_id>')
def view_application(applicant_id):
    if not is_admin():
        flash("Unauthorized access!", "error")
        return redirect(url_for('index'))

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    
    query = '''
        SELECT p.*, pr.experience, pr.pref_os, pr.primary_skill, pr.job_type, pr.relocate,
               s.desired_role, s.salary_currency, s.expected_salary, s.payment_method, s.start_date,
               f.cover_letter
        FROM personal_details p
        LEFT JOIN professional_profile pr ON p.id = pr.applicant_id
        LEFT JOIN salary_and_role s ON p.id = s.applicant_id
        LEFT JOIN final_submission f ON p.id = f.applicant_id
        WHERE p.id = %s
    '''
    cursor.execute(query, (applicant_id,))
    application_data = cursor.fetchone()
    
    cursor.close()
    conn.close()

    return render_template('admin/admin_view.html', app_data=application_data)

@app.route('/admin/delete_application/<int:applicant_id>', methods=['POST'])
def delete_application(applicant_id):
    if not is_admin():
        flash("Unauthorized access!", "error")
        return redirect(url_for('index'))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM personal_details WHERE id = %s", (applicant_id,))
        conn.commit()
        flash("Application deleted successfully.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error deleting application: {str(e)}", "error")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('admin_dashboard'))

# ------------------------------------------
# SUPER ADMIN EXCLUSIVE ROUTES
# ------------------------------------------

@app.route('/admin/change_role/<int:target_user_id>', methods=['POST'])
def change_role(target_user_id):
    if not is_super_admin():
        flash("Permission denied! Only Super Admins can change roles.", "error")
        return redirect(url_for('admin_dashboard'))
    
    # SuperAdmin demotion prevantion
    if target_user_id == session['user_id']:
        flash("You cannot change your own Super Admin role!", "error")
        return redirect(url_for('admin_dashboard'))

    new_role = request.form.get('new_role') # 'user' or 'admin'
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET role = %s WHERE id = %s", (new_role, target_user_id))
        conn.commit()
        flash(f"User role updated to {new_role.capitalize()} successfully.", "success")
    except Exception as e:
        conn.rollback()
        flash("Error updating role.", "error")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_user/<int:target_user_id>', methods=['POST'])
def delete_user(target_user_id):
    if not is_super_admin():
        flash("Permission denied! Only Super Admins can delete users.", "error")
        return redirect(url_for('admin_dashboard'))

    if target_user_id == session['user_id']:
        flash("You cannot delete your own account!", "error")
        return redirect(url_for('admin_dashboard'))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # ON DELETE CASCADE
        cursor.execute("DELETE FROM users WHERE id = %s", (target_user_id,))
        conn.commit()
        flash("User and their data deleted successfully.", "success")
    except Exception as e:
        conn.rollback()
        flash("Error deleting user.", "error")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
