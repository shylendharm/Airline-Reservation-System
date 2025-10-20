import sqlite3
from datetime import datetime, timedelta

# Connect to database
conn = sqlite3.connect('db.sqlite')
cursor = conn.cursor()

# Check for JFK to CDG flights specifically
origin_code = 'JFK'
dest_code = 'CDG'
search_date = '2025-10-22'

print(f"Looking for flights from {origin_code} to {dest_code} on {search_date}")

# Check if the airports exist
cursor.execute("SELECT id, code, name FROM airports WHERE code = ? OR code = ?", (origin_code, dest_code))
airports = cursor.fetchall()
print(f"Found airports: {airports}")

# Check for flights between these airports on the specific date
cursor.execute("""
    SELECT f.id, f.flight_number, a1.code, a2.code, f.departure_time, f.available_seats
    FROM flights f
    JOIN airports a1 ON f.origin_airport_id = a1.id
    JOIN airports a2 ON f.destination_airport_id = a2.id
    WHERE a1.code = ? AND a2.code = ? AND DATE(f.departure_time) = ?
""", (origin_code, dest_code, search_date))

flights = cursor.fetchall()
print(f"Found {len(flights)} flights from {origin_code} to {dest_code} on {search_date}")
for flight in flights:
    print(f"  Flight ID: {flight[0]}, Number: {flight[1]}, Departure: {flight[4]}, Available Seats: {flight[5]}")

# Check for any flights on that date regardless of route
cursor.execute("""
    SELECT COUNT(*) 
    FROM flights 
    WHERE DATE(departure_time) = ?
""", (search_date,))

total_flights_date = cursor.fetchone()[0]
print(f"Total flights on {search_date}: {total_flights_date}")

# Check for flights in the next few days
start_date = datetime.now().strftime('%Y-%m-%d')
end_date = (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')

cursor.execute("""
    SELECT COUNT(*) 
    FROM flights 
    WHERE DATE(departure_time) BETWEEN ? AND ?
""", (start_date, end_date))

flights_range = cursor.fetchone()[0]
print(f"Total flights in the next 5 days ({start_date} to {end_date}): {flights_range}")

# Show all airport codes in the database
cursor.execute("SELECT code, name FROM airports ORDER BY code")
all_airports = cursor.fetchall()
print(f"\nAll airports in database:")
for code, name in all_airports:
    print(f"  {code}: {name}")

conn.close()