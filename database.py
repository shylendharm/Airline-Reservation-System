import sqlite3
import hashlib
import random
from datetime import datetime, timedelta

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

def add_sample_data():
    """Add sample data to the database"""
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    
    # Add sample airports
    airports = [
        ('JFK', 'John F. Kennedy International Airport', 'New York', 'USA'),
        ('LAX', 'Los Angeles International Airport', 'Los Angeles', 'USA'),
        ('LHR', 'Heathrow Airport', 'London', 'UK'),
        ('CDG', 'Charles de Gaulle Airport', 'Paris', 'France'),
        ('NRT', 'Narita International Airport', 'Tokyo', 'Japan'),
        ('DXB', 'Dubai International Airport', 'Dubai', 'UAE'),
        ('SIN', 'Singapore Changi Airport', 'Singapore', 'Singapore'),
        ('FRA', 'Frankfurt Airport', 'Frankfurt', 'Germany'),
        ('AMS', 'Amsterdam Airport Schiphol', 'Amsterdam', 'Netherlands'),
        ('IST', 'Istanbul Airport', 'Istanbul', 'Turkey')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO airports (code, name, city, country)
        VALUES (?, ?, ?, ?)
    ''', airports)
    
    # Add sample flights that repeat daily
    import random
    from datetime import datetime, timedelta
    
    # Clear existing flights to avoid conflicts
    cursor.execute('DELETE FROM flights')
    
    # Generate 50 flights that repeat daily for the next 30 days
    # Use a more systematic approach to ensure all major routes are covered
    airports_codes = {'JFK': 1, 'LAX': 2, 'LHR': 3, 'CDG': 4, 'NRT': 5, 'DXB': 6, 'SIN': 7, 'FRA': 8, 'AMS': 9, 'IST': 10}
    airports_ids = list(airports_codes.values())  # IDs of the airports we just inserted
    
    # Ensure popular routes are included by having dedicated route generation
    popular_routes = [
        ('JFK', 'LAX'), ('LAX', 'JFK'),  # NYC to LA and back
        ('JFK', 'LHR'), ('LHR', 'JFK'),  # NYC to London and back
        ('LAX', 'LHR'), ('LHR', 'LAX'),  # LA to London and back
        ('JFK', 'CDG'), ('CDG', 'JFK'),  # NYC to Paris and back
        ('LAX', 'CDG'), ('CDG', 'LAX'),  # LA to Paris and back
        ('JFK', 'FRA'), ('FRA', 'JFK'),  # NYC to Frankfurt and back
        ('LAX', 'FRA'), ('FRA', 'LAX'),  # LA to Frankfurt and back
    ]
    
    # First, create the popular routes
    for i in range(25):  # 25 flights for each popular route
        for origin_code, dest_code in popular_routes:
            origin_id = airports_codes[origin_code]
            destination_id = airports_codes[dest_code]
            
            # Generate a random time for departure (between 00:00 and 23:59)
            departure_hour = random.randint(0, 22)  # Max 22 to ensure arrival can be after departure
            departure_minute = random.randint(0, 59)
            
            # Calculate arrival time (random duration between 1 and 16 hours)
            duration_hours = random.randint(1, 16)
            arrival_hour = (departure_hour + duration_hours) % 24
            arrival_minute = departure_minute
            
            # Generate random price between $100 and $2000
            price = round(random.uniform(100, 2000), 2)
            
            # Generate random number of seats between 100 and 400
            total_seats = random.randint(100, 400)
            
            # Create flight for the next 30 days
            for day_offset in range(30):  # Next 30 days
                departure_date = (datetime.now() + timedelta(days=day_offset)).replace(hour=departure_hour, minute=departure_minute, second=0, microsecond=0)
                arrival_date = departure_date + timedelta(hours=duration_hours)
                
                # Generate flight number
                flight_number = f"AR{random.randint(100, 999):03d}"
                
                cursor.execute('''
                    INSERT INTO flights (flight_number, origin_airport_id, destination_airport_id, departure_time, arrival_time, price, total_seats, available_seats)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (flight_number, origin_id, destination_id, departure_date.strftime('%Y-%m-%d %H:%M:%S'), 
                      arrival_date.strftime('%Y-%m-%d %H:%M:%S'), price, total_seats, total_seats))
    
    # Then create more varied flights using the original random approach
    for i in range(25):  # Additional 25 random flights
        # Randomly select origin and destination airports (different from each other)
        origin_id = random.choice(airports_ids)
        destination_id = random.choice([aid for aid in airports_ids if aid != origin_id])
        
        # Generate a random time for departure (between 00:00 and 23:59)
        departure_hour = random.randint(0, 22)  # Max 22 to ensure arrival can be after departure
        departure_minute = random.randint(0, 59)
        
        # Calculate arrival time (random duration between 1 and 16 hours)
        duration_hours = random.randint(1, 16)
        arrival_hour = (departure_hour + duration_hours) % 24
        arrival_minute = departure_minute
        
        # Generate random price between $100 and $2000
        price = round(random.uniform(100, 2000), 2)
        
        # Generate random number of seats between 100 and 400
        total_seats = random.randint(100, 400)
        
        # Create flight for the next 30 days
        for day_offset in range(30):  # Next 30 days
            departure_date = (datetime.now() + timedelta(days=day_offset)).replace(hour=departure_hour, minute=departure_minute, second=0, microsecond=0)
            arrival_date = departure_date + timedelta(hours=duration_hours)
            
            # Generate flight number
            flight_number = f"AR{random.randint(100, 999):03d}"
            
            cursor.execute('''
                INSERT INTO flights (flight_number, origin_airport_id, destination_airport_id, departure_time, arrival_time, price, total_seats, available_seats)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (flight_number, origin_id, destination_id, departure_date.strftime('%Y-%m-%d %H:%M:%S'), 
                  arrival_date.strftime('%Y-%m-%d %H:%M:%S'), price, total_seats, total_seats))
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    add_sample_data()
    print("Database initialized with sample data!")