from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import hashlib
import os
import random
from functools import wraps
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

def init_db():
    """Initialize the database with required tables"""
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    
    # Users table for authentication
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_admin INTEGER DEFAULT 0
        )
    ''')
    
    # Airports table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS airports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            country TEXT NOT NULL
        )
    ''')
    
    # Flights table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS flights (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flight_number TEXT NOT NULL,
            origin_airport_id INTEGER NOT NULL,
            destination_airport_id INTEGER NOT NULL,
            departure_time TIMESTAMP NOT NULL,
            arrival_time TIMESTAMP NOT NULL,
            price REAL NOT NULL,
            total_seats INTEGER NOT NULL,
            available_seats INTEGER NOT NULL,
            FOREIGN KEY (origin_airport_id) REFERENCES airports (id),
            FOREIGN KEY (destination_airport_id) REFERENCES airports (id)
        )
    ''')
    
    # Bookings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            flight_id INTEGER NOT NULL,
            booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            seat_number TEXT NOT NULL,
            total_price REAL NOT NULL,
            status TEXT DEFAULT 'confirmed',
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (flight_id) REFERENCES flights (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def hash_password(password):
    """Hash a password for storing."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def check_password(hashed_password, password):
    """Check a password against a stored hash."""
    return hashed_password == hash_password(password)

def login_required(f):
    """Decorator to require login for certain routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin access for certain routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        conn = sqlite3.connect('db.sqlite')
        cursor = conn.cursor()
        cursor.execute('SELECT is_admin FROM users WHERE id = ?', (session['user_id'],))
        user = cursor.fetchone()
        conn.close()
        if not user or user[0] != 1:
            flash('Admin access required!', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return render_template('register.html')
        
        password_hash = hash_password(password)
        
        conn = sqlite3.connect('db.sqlite')
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            conn.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists!', 'error')
            return render_template('register.html')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect('db.sqlite')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, username, password_hash, is_admin
            FROM users
            WHERE username = ?
        ''', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['is_admin'] = user[3]
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/cancel_booking/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    """Cancel a specific booking"""
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    
    try:
        # Get the booking details first to verify it belongs to the user and get flight_id
        cursor.execute('''
            SELECT flight_id, status FROM bookings 
            WHERE id = ? AND user_id = ?
        ''', (booking_id, session['user_id']))
        
        booking = cursor.fetchone()
        
        if not booking:
            flash('Booking not found or you do not have permission to cancel it.', 'error')
            return redirect(url_for('dashboard'))
        
        if booking[1] == 'cancelled':  # Check if already cancelled
            flash('This booking is already cancelled.', 'error')
            return redirect(url_for('dashboard'))
        
        # Update the booking status to cancelled
        cursor.execute('''
            UPDATE bookings SET status = 'cancelled' 
            WHERE id = ?
        ''', (booking_id,))
        
        # Update the flight's available seats (increment by 1)
        cursor.execute('''
            UPDATE flights 
            SET available_seats = available_seats + 1
            WHERE id = ?
        ''', (booking[0],))
        
        conn.commit()
        flash('Booking cancelled successfully!', 'success')
        
    except Exception as e:
        conn.rollback()
        flash(f'Error cancelling booking: {str(e)}', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard showing bookings"""
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT b.id, f.flight_number, a1.name as origin, a2.name as destination, 
               f.departure_time, f.arrival_time, b.booking_date, b.seat_number, b.total_price, b.status
        FROM bookings b
        JOIN flights f ON b.flight_id = f.id
        JOIN airports a1 ON f.origin_airport_id = a1.id
        JOIN airports a2 ON f.destination_airport_id = a2.id
        WHERE b.user_id = ?
        ORDER BY b.booking_date DESC
    ''', (session['user_id'],))
    
    bookings = cursor.fetchall()
    conn.close()
    
    return render_template('dashboard.html', bookings=bookings)

@app.route('/search_flights', methods=['GET', 'POST'])
@login_required
def search_flights():
    """Search for available flights"""
    if request.method == 'POST':
        origin = request.form.get('origin')
        destination = request.form.get('destination')
        departure_date = request.form.get('departure_date')
        
        conn = sqlite3.connect('db.sqlite')
        cursor = conn.cursor()
        
        # Try different date filtering approaches
        cursor.execute('''
            SELECT f.id, f.flight_number, a1.name as origin, a2.name as destination,
                   f.departure_time, f.arrival_time, f.price, f.available_seats
            FROM flights f
            JOIN airports a1 ON f.origin_airport_id = a1.id
            JOIN airports a2 ON f.destination_airport_id = a2.id
            WHERE a1.code = ? AND a2.code = ? AND DATE(f.departure_time) = ?
            AND f.available_seats > 0
        ''', (origin, destination, departure_date))
        
        flights = cursor.fetchall()
        
        # If no flights found with DATE function, try with LIKE
        if not flights:
            cursor.execute('''
                SELECT f.id, f.flight_number, a1.name as origin, a2.name as destination,
                       f.departure_time, f.arrival_time, f.price, f.available_seats
                FROM flights f
                JOIN airports a1 ON f.origin_airport_id = a1.id
                JOIN airports a2 ON f.destination_airport_id = a2.id
                WHERE a1.code = ? AND a2.code = ? AND f.departure_time LIKE ?
                AND f.available_seats > 0
            ''', (origin, destination, f"{departure_date}%"))
            
            flights = cursor.fetchall()
        
        conn.close()
        
        return render_template('search_results.html', flights=flights, 
                              origin=origin, destination=destination, 
                              departure_date=departure_date)
    
    # Get all airports to populate the search form
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    cursor.execute('SELECT code, name FROM airports ORDER BY name')
    airports = cursor.fetchall()
    conn.close()
    
    return render_template('search_flights.html', airports=airports)

@app.route('/book_flight/<int:flight_id>', methods=['GET', 'POST'])
@login_required
def book_flight(flight_id):
    """Book a specific flight"""
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    
    # Get flight details
    cursor.execute('''
        SELECT f.id, f.flight_number, a1.name as origin, a2.name as destination,
               f.departure_time, f.arrival_time, f.price, f.available_seats
        FROM flights f
        JOIN airports a1 ON f.origin_airport_id = a1.id
        JOIN airports a2 ON f.destination_airport_id = a2.id
        WHERE f.id = ?
    ''', (flight_id,))
    
    flight = cursor.fetchone()
    
    if not flight:
        flash('Flight not found!', 'error')
        return redirect(url_for('search_flights'))
    
    if flight[7] <= 0:  # available_seats
        flash('No seats available for this flight!', 'error')
        return redirect(url_for('search_flights'))
    
    if request.method == 'POST':
        # Process booking
        # In a real system, we would have seat selection
        # For now, we'll assign a seat number
        seat_number = f"A{random.randint(1, flight[7])}"  # Assign a random available seat
        
        # Calculate total price
        total_price = flight[6]  # price
        
        # Insert booking record
        cursor.execute('''
            INSERT INTO bookings (user_id, flight_id, seat_number, total_price)
            VALUES (?, ?, ?, ?)
        ''', (session['user_id'], flight_id, seat_number, total_price))
        
        # Update available seats
        cursor.execute('''
            UPDATE flights SET available_seats = available_seats - 1
            WHERE id = ?
        ''', (flight_id,))
        
        conn.commit()
        conn.close()
        
        flash('Flight booked successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    conn.close()
    return render_template('book_flight.html', flight=flight)

@app.route('/admin')
@admin_required
def admin():
    """Admin dashboard"""
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    
    # Get all flights
    cursor.execute('''
        SELECT f.id, f.flight_number, a1.name as origin, a2.name as destination,
               f.departure_time, f.arrival_time, f.price, f.total_seats, f.available_seats
        FROM flights f
        JOIN airports a1 ON f.origin_airport_id = a1.id
        JOIN airports a2 ON f.destination_airport_id = a2.id
        ORDER BY f.departure_time
    ''')
    
    flights = cursor.fetchall()
    
    # Get all bookings
    cursor.execute('''
        SELECT b.id, u.username, f.flight_number, b.booking_date, b.seat_number, b.total_price, b.status
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN flights f ON b.flight_id = f.id
        ORDER BY b.booking_date DESC
    ''')
    
    bookings = cursor.fetchall()
    
    # Get all airports for the add flight form
    cursor.execute('SELECT code, name FROM airports ORDER BY name')
    airports = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin.html', flights=flights, bookings=bookings, airports=airports)

@app.route('/admin/add_flight', methods=['POST'])
@admin_required
def add_flight():
    """Admin: Add a new flight"""
    flight_number = request.form['flight_number']
    origin_airport_code = request.form['origin_airport']
    destination_airport_code = request.form['destination_airport']
    departure_time = request.form['departure_time']
    arrival_time = request.form['arrival_time']
    price = float(request.form['price'])
    total_seats = int(request.form['total_seats'])
    
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    
    # Get airport IDs
    cursor.execute('SELECT id FROM airports WHERE code = ?', (origin_airport_code,))
    origin_id = cursor.fetchone()
    
    cursor.execute('SELECT id FROM airports WHERE code = ?', (destination_airport_code,))
    destination_id = cursor.fetchone()
    
    if not origin_id or not destination_id:
        flash('Invalid airport code!', 'error')
        conn.close()
        return redirect(url_for('admin'))
    
    cursor.execute('''
        INSERT INTO flights (flight_number, origin_airport_id, destination_airport_id, 
                            departure_time, arrival_time, price, total_seats, available_seats)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (flight_number, origin_id[0], destination_id[0], departure_time, 
          arrival_time, price, total_seats, total_seats))
    
    conn.commit()
    conn.close()
    
    flash('Flight added successfully!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/delete_flight/<int:flight_id>')
@admin_required
def delete_flight(flight_id):
    """Admin: Delete a flight"""
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    
    # Delete bookings for this flight first (due to foreign key constraints)
    cursor.execute('DELETE FROM bookings WHERE flight_id = ?', (flight_id,))
    
    # Then delete the flight
    cursor.execute('DELETE FROM flights WHERE id = ?', (flight_id,))
    
    conn.commit()
    conn.close()
    
    flash('Flight deleted successfully!', 'success')
    return redirect(url_for('admin'))

# Initialize database with sample data when the application starts
try:
    init_db()
    import database
    database.add_sample_data()
    print("Database initialized successfully!")
except Exception as e:
    print(f"Error initializing database: {e}")

if __name__ == '__main__':
    app.run(debug=True)