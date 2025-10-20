import sqlite3
from datetime import datetime, timedelta

# Connect to database
conn = sqlite3.connect('db.sqlite')
cursor = conn.cursor()

# Count total flights in the database
cursor.execute("SELECT COUNT(*) FROM flights")
total_flights = cursor.fetchone()[0]
print(f"Total flights in database: {total_flights}")

# Check flights for the next few days
start_date = datetime.now().strftime('%Y-%m-%d')
end_date = (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')

print(f"\nFlights available from {start_date} to {end_date}:")
cursor.execute("""
    SELECT COUNT(*) 
    FROM flights 
    WHERE DATE(departure_time) BETWEEN ? AND ? 
    AND available_seats > 0
""", (start_date, end_date))

available_count = cursor.fetchone()[0]
print(f"Available flights in the next 3 days: {available_count}")

# Show some example flights
print(f"\nSample flights in the next 3 days:")
cursor.execute("""
    SELECT f.flight_number, a1.code || ' - ' || a1.name as origin, 
           a2.code || ' - ' || a2.name as destination,
           f.departure_time, f.arrival_time, f.price, f.available_seats
    FROM flights f
    JOIN airports a1 ON f.origin_airport_id = a1.id
    JOIN airports a2 ON f.destination_airport_id = a2.id
    WHERE DATE(f.departure_time) BETWEEN ? AND ?
    LIMIT 10
""", (start_date, end_date))

flights = cursor.fetchall()
for flight in flights:
    print(f"Flight: {flight[0]} | {flight[1][:20]}... -> {flight[2][:20]}... | "
          f"Dep: {flight[3][:16]} | Arr: {flight[4][:16]} | Price: ${flight[5]} | Seats: {flight[6]}")

# If no flights are showing as available, reset all available seats to be equal to total seats
if available_count == 0:
    print("\nNo available seats found. Resetting all flights to full capacity...")
    cursor.execute("UPDATE flights SET available_seats = total_seats")
    conn.commit()
    print("Reset complete. All flights now have full capacity.")

conn.close()