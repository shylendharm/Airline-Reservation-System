import sqlite3
from datetime import datetime

# Connect to database
conn = sqlite3.connect('db.sqlite')
cursor = conn.cursor()

# Let's test with a specific date example
test_date = '2025-10-22'

print(f"Testing different date formats for {test_date}:")

# Original query
cursor.execute("""
    SELECT COUNT(*) FROM flights f
    JOIN airports a1 ON f.origin_airport_id = a1.id
    JOIN airports a2 ON f.destination_airport_id = a2.id
    WHERE a1.code = 'JFK' AND a2.code = 'LAX' AND DATE(f.departure_time) = ?
    AND f.available_seats > 0
""", (test_date,))
result1 = cursor.fetchone()[0]
print(f"DATE(f.departure_time) = '{test_date}': {result1} results")

# Try without DATE function
cursor.execute("""
    SELECT COUNT(*) FROM flights f
    JOIN airports a1 ON f.origin_airport_id = a1.id
    JOIN airports a2 ON f.destination_airport_id = a2.id
    WHERE a1.code = 'JFK' AND a2.code = 'LAX' AND f.departure_time LIKE ?
    AND f.available_seats > 0
""", (f"{test_date}%",))
result2 = cursor.fetchone()[0]
print(f"departure_time LIKE '{test_date}%': {result2} results")

# Check actual format of dates in database
cursor.execute("SELECT departure_time FROM flights WHERE departure_time LIKE '2025-10%' LIMIT 5")
sample_dates = cursor.fetchall()
print(f"\nSample date formats in database:")
for date in sample_dates:
    print(f"  '{date[0]}'")

conn.close()