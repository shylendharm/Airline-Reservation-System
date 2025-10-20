import sqlite3
from datetime import datetime

# Connect to database
conn = sqlite3.connect('db.sqlite')
cursor = conn.cursor()

print("=== Database Verification ===\n")

# Check if database tables exist and have data
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print(f"Tables in database: {[table[0] for table in tables]}")

# Check airports table
cursor.execute("SELECT COUNT(*) FROM airports")
airport_count = cursor.fetchone()[0]
print(f"Airports in database: {airport_count}")

if airport_count > 0:
    print("Airports:")
    cursor.execute("SELECT code, name FROM airports")
    for code, name in cursor.fetchall():
        print(f"  {code}: {name}")

# Check flights table
cursor.execute("SELECT COUNT(*) FROM flights")
flight_count = cursor.fetchone()[0]
print(f"Flights in database: {flight_count}")

if flight_count > 0:
    print("\nFirst few flights:")
    cursor.execute("""
        SELECT f.flight_number, 
               (SELECT code FROM airports WHERE id = f.origin_airport_id) as origin_code,
               (SELECT code FROM airports WHERE id = f.destination_airport_id) as dest_code,
               f.departure_time
        FROM flights f
        LIMIT 10
    """)
    
    for flight_num, origin_code, dest_code, departure in cursor.fetchall():
        print(f"  {flight_num}: {origin_code} -> {dest_code} at {departure}")

# Test the exact search query used in the app
print("\n=== Testing Search Query ===")
origin = 'JFK'
dest = 'LAX'
search_date = '2025-10-22'  # Use a date that should exist

print(f"Searching for flights: {origin} -> {dest} on {search_date}")

cursor.execute("""
    SELECT f.id, f.flight_number, a1.name, a2.name, f.departure_time
    FROM flights f
    JOIN airports a1 ON f.origin_airport_id = a1.id
    JOIN airports a2 ON f.destination_airport_id = a2.id
    WHERE a1.code = ? AND a2.code = ? AND DATE(f.departure_time) = ?
    AND f.available_seats > 0
""", (origin, dest, search_date))

results = cursor.fetchall()
print(f"Query results: {len(results)} flights found")

for r in results:
    print(f"  Flight ID: {r[0]}, Number: {r[1]}, {r[2]} -> {r[3]}, {r[4]}")

# Check if there are any flights on that date at all
print(f"\nChecking if any flights exist on {search_date}:")
cursor.execute("SELECT COUNT(*) FROM flights WHERE DATE(departure_time) = ?", (search_date,))
date_count = cursor.fetchone()[0]
print(f"Flights on {search_date}: {date_count}")

# Check date format in the database
print("\nSample departure times from database:")
cursor.execute("SELECT departure_time FROM flights LIMIT 5")
for row in cursor.fetchall():
    print(f"  {row[0]}")

conn.close()