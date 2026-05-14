from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import get_all_plots, get_user_by_email, get_user_stats, get_user_plots
from database import create_plot, record_payment, get_all_plots, check_user



app = Flask(__name__)
# Secret key is required for session tracking and flash messages


app.secret_key = 'plotyetu_2026_secure_key'


# ROUTE: Home Page (Catalog)
@app.route('/')
def home():
    all_plots = get_all_plots() # Fetch data from DB
    return render_template('home.html', plots=all_plots)

# 1. ROUTE: Show Login Page (GET)
@app.route('/login', methods=['GET'])
def login():
    # This renders the login.html file when you click the link
    return render_template('login.html')

# 2. ROUTE: Process Login Data (POST)
@app.route('/login', methods=['POST'])
def login_post():
    # 1. Get BOTH from the form
    email = request.form.get('email')
    password = request.form.get('password') # <-- If this line is missing, it won't check password
    
    # 2. Pass BOTH to your function in database.py
    user = check_user(email, password)
    
    if user:
        session['user_id'] = user['id']
        session['user_name'] = user['name']
        return redirect(url_for('dashboard'))
    else:
        # This part stops the login if the password is wrong
        flash("Invalid email or password", "danger")
        return redirect(url_for('login'))
    

# ROUTE: User Dashboard (Chart + Table)
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please login to access your dashboard.', 'warning')
        return redirect(url_for('login'))
    
    # Fetch data specifically for the logged-in user
    stats = get_user_stats(session['user_id'])
    my_plots = get_user_plots(session['user_id'])
    
    # Calculate balance for Chart.js logic
    paid = stats['total_paid']
    balance = stats['total_cost'] - paid
    
    return render_template('dashboard.html', plots=my_plots, paid=paid, balance=balance)


#  THE ADMIN PAGE (To see the forms)
@app.route('/admin')
def admin():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # We only use get_all_plots() which IS in your database.py
    all_plots = get_all_plots()   
    return render_template('admin.html', all_plots=all_plots)



#  THE ADD PLOT ROUTE (Your "Stock")
@app.route('/add_plot', methods=['POST'])
def add_plot():
    # Takes the Project, Plot Number, and Price from the form
    create_plot(
        request.form.get('project_id'), 
        request.form.get('plot_number'), 
        request.form.get('price')
    )
    flash("New plot added to stock!") # Flash alert
    return redirect(url_for('admin'))

# THE ADD PAYMENT ROUTE (Your "Sales")
@app.route('/add_payment', methods=['POST'])
def add_payment():
    # Records the money paid against a specific plot
    record_payment(
        request.form.get('plot_id'), 
        request.form.get('amount'), 
        request.form.get('mpesa_code')
    )
    flash("Payment recorded successfully!") # Flash alert
    return redirect(url_for('admin'))







# ROUTE: Logout
@app.route('/logout')
def logout():
    session.clear() # Clear all session data
    flash('Successfully logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Add logic here to save to your 'users' table in database.py
        # Example: create_user(full_name, email, password)
        
        flash("Account created successfully! Please login.", "success")
        return redirect(url_for('login'))
        
    return render_template('register.html')




if __name__ == '__main__':
    app.run(debug=True)


