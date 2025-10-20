// JavaScript for Airline Reservation System

// Set minimum date for flight search to today
document.addEventListener('DOMContentLoaded', function() {
    const departureDateInput = document.getElementById('departure_date');
    if (departureDateInput) {
        const today = new Date().toISOString().split('T')[0];
        departureDateInput.min = today;
    }
    
    // Set default datetime values for admin flight creation
    const departureTimeInput = document.getElementById('departure_time');
    const arrivalTimeInput = document.getElementById('arrival_time');
    if (departureTimeInput && arrivalTimeInput) {
        const now = new Date();
        const later = new Date(now.getTime() + 60 * 60 * 1000); // 1 hour later
        
        departureTimeInput.value = now.toISOString().slice(0, 16);
        arrivalTimeInput.value = later.toISOString().slice(0, 16);
    }
});

// Form validation
function validateFlightSearch() {
    const origin = document.getElementById('origin').value;
    const destination = document.getElementById('destination').value;
    const departureDate = document.getElementById('departure_date').value;
    
    if (!origin || !destination || !departureDate) {
        alert('Please fill in all fields');
        return false;
    }
    
    if (origin === destination) {
        alert('Origin and destination cannot be the same');
        return false;
    }
    
    return true;
}

// Auto-update arrival time based on departure time
function updateArrivalTime() {
    const departureInput = document.getElementById('departure_time');
    const arrivalInput = document.getElementById('arrival_time');
    
    if (departureInput && arrivalInput) {
        const departureTime = new Date(departureInput.value);
        if (!isNaN(departureTime.getTime())) {
            // Add 3 hours as default flight duration
            const arrivalTime = new Date(departureTime.getTime() + 3 * 60 * 60 * 1000);
            arrivalInput.value = arrivalTime.toISOString().slice(0, 16);
        }
    }
}

// Seat selection functionality (simplified)
function selectSeat(seatNumber) {
    // This would be expanded in a real system
    document.getElementById('selected-seat').value = seatNumber;
    // Highlight selected seat
    const seats = document.querySelectorAll('.seat');
    seats.forEach(seat => seat.classList.remove('selected'));
    event.target.classList.add('selected');
}