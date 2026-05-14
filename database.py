import psycopg2
from psycopg2.extras import RealDictCursor

# Function to establish connection with PostgreSQL
def get_db_connection():
    return psycopg2.connect(
        host="localhost",
        database="plotyetu_db",
        user="postgres",
        password="1956", # UPDATED: Ensure this matches your local PG password
        cursor_factory=RealDictCursor # Returns data as dictionaries for easier use in HTML
    )

# Fetches all plots joined with project names for the home page catalog
def get_all_plots():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        SELECT p.*, pr.name as project_name, pr.location 
        FROM plots p 
        JOIN projects pr ON p.project_id = pr.id 
        ORDER BY p.id ASC
    ''')
    data = cur.fetchall()
    cur.close()
    conn.close()
    return data

# Retrieves a user by email for the login process
def get_user_by_email(email):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM users WHERE phone = %s', (email,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user

# Calculates total financial stats (Paid vs Balance) for Chart.js visualization
def get_user_stats(user_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        SELECT 
            COALESCE(SUM(p.price), 0) as total_cost,
            COALESCE(SUM(pay.amount), 0) as total_paid
        FROM plots p
        LEFT JOIN payments pay ON p.id = pay.plot_id
        WHERE pay.user_id = %s
    ''', (user_id,))
    stats = cur.fetchone()
    cur.close()
    conn.close()
    return stats

# Gets specific plot details and individual payment totals for the dashboard table
def get_user_plots(user_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        SELECT p.*, COALESCE(SUM(pay.amount), 0) as paid
        FROM plots p
        LEFT JOIN payments pay ON p.id = pay.plot_id
        WHERE pay.user_id = %s
        GROUP BY p.id
    ''', (user_id,))
    plots = cur.fetchall()
    cur.close()
    conn.close()
    return plots


# Function to add a new plot to the stock
def create_plot(plot_number, price):
    conn = get_db_connection()
    cur = conn.cursor()
    # We use project_id = 1 as a default since we are keeping it simple
    cur.execute('INSERT INTO plots (plot_number, price, project_id) VALUES (%s, %s, 1)', 
                (plot_number, price))
    conn.commit()
    cur.close()
    conn.close()

# Function to record a payment for a plot
def record_payment(plot_id, amount, mpesa_code):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO payments (plot_id, amount, mpesa_code) VALUES (%s, %s, %s)', 
                (plot_id, amount, mpesa_code))
    conn.commit()
    cur.close()
    conn.close()



def check_user(email, password):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    # This query verifies the email and password against your users table
    cur.execute('SELECT * FROM users WHERE email = %s AND password = %s', (email, password))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user  