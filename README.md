# Airline Reservation System

A complete airline reservation system with user authentication, flight search, booking functionality, and admin panel.

## Features

- User registration and login system
- Flight search and booking
- User dashboard to view bookings
- Admin panel to manage flights
- SQLite database for data storage
- Responsive web interface

## Installation

1. Clone or download this repository to your local machine
2. Navigate to the project directory in your terminal
3. Install the required dependencies:

```
pip install -r requirements.txt
```

4. Run the application:

```
python app.py
```

5. Open your browser and go to `http://127.0.0.1:5000/`

## Usage

1. Register a new account or use an existing one to login
2. Search for flights using the search form
3. Book available flights
4. View your bookings in the dashboard
5. Admin users can manage flights through the admin panel

## Admin Access

To create an admin account, you'll need to manually update a user in the database:
1. Set the `is_admin` field to 1 for a specific user in the users table
2. The admin will then have access to the admin panel

## Project Structure

```
airline-reservation-system/
├── app.py                 # Main Flask application
├── database.py           # Database schema and initialization
├── requirements.txt      # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css    # Custom styles
│   ├── js/
│   │   └── main.js      # JavaScript functionality
│   └── images/          # Image assets
└── templates/            # HTML templates
    ├── base.html        # Base template
    ├── index.html       # Home page
    ├── login.html       # Login page
    ├── register.html    # Registration page
    ├── dashboard.html   # User dashboard
    ├── search_flights.html # Flight search
    ├── search_results.html # Search results
    ├── book_flight.html # Booking confirmation
    └── admin.html       # Admin panel
```

## Database Schema

The application uses SQLite with the following tables:
- `users`: Stores user information and authentication details
- `airports`: Contains airport information
- `flights`: Contains flight details
- `bookings`: Stores booking information

## Security

- Passwords are hashed using SHA-256 before storage
- Session management for user authentication
- Input validation to prevent SQL injection

## Technologies Used

- Python (Flask framework)
- SQLite (database)
- HTML5, CSS3, JavaScript (frontend)
- Bootstrap (responsive design)