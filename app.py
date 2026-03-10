from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Movie, Theater, Showtime, Booking
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret-key'

# PostgreSQL configuration - Use raw string for password with special characters
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:Shakir%40786@localhost:5432/movie_booking'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def home():
    try:
        # Get featured movies
        featured_movies = Movie.query.order_by(Movie.release_date.desc()).limit(8).all()
        
        # Get current showtimes
        current_showtimes = Showtime.query.filter(
            Showtime.show_datetime >= datetime.now()
        ).join(Movie).join(Theater).limit(6).all()
        
        return render_template('home.html', 
                             featured_movies=featured_movies,
                             current_showtimes=current_showtimes)
    except Exception as e:
        print(f"Home page error: {e}")
        # Return empty data if tables don't exist yet
        return render_template('home.html', 
                             featured_movies=[], 
                             current_showtimes=[])

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('register'))
        
        user = User(username=username, email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    try:
        # Get user's bookings
        user_bookings = Booking.query.filter_by(user_id=current_user.id)\
            .join(Showtime)\
            .join(Movie)\
            .join(Theater)\
            .order_by(Booking.booking_date.desc())\
            .all()
        
        # Get available movies for booking
        available_movies = Movie.query.join(Showtime)\
            .filter(Showtime.show_datetime >= datetime.now())\
            .filter(Showtime.available_seats > 0)\
            .distinct()\
            .all()
        
        # Get all movies for admin management
        all_movies = Movie.query.all() if current_user.is_admin else []
        
        return render_template('dashboard.html', 
                             bookings=user_bookings,
                             available_movies=available_movies,
                             all_movies=all_movies,
                             now=datetime.now())
    except Exception as e:
        print(f"Dashboard error: {e}")
        flash('Error loading dashboard. Please try again.', 'error')
        return render_template('dashboard.html', 
                             bookings=[], 
                             available_movies=[], 
                             all_movies=[],
                             now=datetime.now())

# ========== MOVIE CRUD OPERATIONS ========== #

# CREATE - Add New Movie
@app.route('/movies/add', methods=['POST'])
@login_required
def add_movie():
    if not current_user.is_admin:
        flash('Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        movie = Movie(
            title=request.form['title'],
            genre=request.form['genre'],
            duration=int(request.form['duration']),
            rating=request.form['rating'],
            description=request.form['description'],
            release_date=datetime.strptime(request.form['release_date'], '%Y-%m-%d').date()
        )
        
        db.session.add(movie)
        db.session.commit()
        flash('Movie added successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error adding movie. Please try again.', 'error')
        print(f"Add movie error: {str(e)}")
    
    return redirect(url_for('dashboard'))

# READ - Get All Movies (API Endpoint)
@app.route('/api/movies')
def get_movies():
    try:
        movies = Movie.query.all()
        movies_data = []
        for movie in movies:
            movies_data.append({
                'id': movie.id,
                'title': movie.title,
                'genre': movie.genre,
                'duration': movie.duration,
                'rating': movie.rating,
                'release_date': movie.release_date.strftime('%Y-%m-%d')
            })
        return jsonify(movies_data)
    except Exception as e:
        return jsonify([])

# UPDATE - Edit Movie
@app.route('/movies/update/<int:movie_id>', methods=['POST'])
@login_required
def update_movie(movie_id):
    if not current_user.is_admin:
        flash('Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        movie = Movie.query.get_or_404(movie_id)
        
        movie.title = request.form['title']
        movie.genre = request.form['genre']
        movie.duration = int(request.form['duration'])
        movie.rating = request.form['rating']
        movie.description = request.form['description']
        movie.release_date = datetime.strptime(request.form['release_date'], '%Y-%m-%d').date()
        
        db.session.commit()
        flash('Movie updated successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error updating movie. Please try again.', 'error')
        print(f"Update movie error: {str(e)}")
    
    return redirect(url_for('dashboard'))

# DELETE - Remove Movie
@app.route('/movies/delete/<int:movie_id>', methods=['POST'])
@login_required
def delete_movie(movie_id):
    if not current_user.is_admin:
        flash('Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        movie = Movie.query.get_or_404(movie_id)
        
        # Check if there are any showtimes for this movie
        if Showtime.query.filter_by(movie_id=movie_id).first():
            flash('Cannot delete movie with existing showtimes', 'error')
            return redirect(url_for('dashboard'))
        
        db.session.delete(movie)
        db.session.commit()
        flash('Movie deleted successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error deleting movie. Please try again.', 'error')
        print(f"Delete movie error: {str(e)}")
    
    return redirect(url_for('dashboard'))

# ========== BOOKING CRUD OPERATIONS ========== #

# CREATE - Book Ticket
@app.route('/book_ticket', methods=['POST'])
@login_required
def book_ticket():
    try:
        showtime_id = request.form['showtime_id']
        seats = int(request.form['seats'])
        
        showtime = Showtime.query.get_or_404(showtime_id)
        
        if seats <= 0:
            flash('Please select at least 1 seat', 'error')
            return redirect(url_for('dashboard'))
        
        if showtime.available_seats < seats:
            flash(f'Only {showtime.available_seats} seats available', 'error')
            return redirect(url_for('dashboard'))
        
        total_amount = showtime.price * seats
        
        # Create booking
        booking = Booking(
            user_id=current_user.id,
            showtime_id=showtime_id,
            seats_booked=seats,
            total_amount=total_amount
        )
        
        # Update available seats
        showtime.available_seats -= seats
        
        db.session.add(booking)
        db.session.commit()
        
        flash(f'Successfully booked {seats} ticket(s)! Total: ${total_amount:.2f}', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error booking tickets. Please try again.', 'error')
        print(f"Booking error: {str(e)}")
    
    return redirect(url_for('dashboard'))

# UPDATE - Update Booking
@app.route('/update_booking/<int:booking_id>', methods=['POST'])
@login_required
def update_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    
    if booking.user_id != current_user.id:
        flash('Unauthorized action', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        new_seats = int(request.form['seats'])
        showtime = booking.showtime
        
        if new_seats <= 0:
            flash('Please select at least 1 seat', 'error')
            return redirect(url_for('dashboard'))
        
        seat_diff = new_seats - booking.seats_booked
        
        if seat_diff > showtime.available_seats:
            flash(f'Only {showtime.available_seats} additional seats available', 'error')
            return redirect(url_for('dashboard'))
        
        booking.seats_booked = new_seats
        booking.total_amount = showtime.price * new_seats
        showtime.available_seats -= seat_diff
        
        db.session.commit()
        flash('Booking updated successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error updating booking. Please try again.', 'error')
        print(f"Update error: {str(e)}")
    
    return redirect(url_for('dashboard'))

# DELETE - Cancel Booking
@app.route('/cancel_booking/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    
    if booking.user_id != current_user.id:
        flash('Unauthorized action', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        showtime = booking.showtime
        showtime.available_seats += booking.seats_booked
        booking.status = 'cancelled'
        
        db.session.commit()
        flash('Booking cancelled successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error cancelling booking. Please try again.', 'error')
        print(f"Cancellation error: {str(e)}")
    
    return redirect(url_for('dashboard'))

# ========== SHOWTIME MANAGEMENT ========== #

@app.route('/showtimes/add', methods=['POST'])
@login_required
def add_showtime():
    if not current_user.is_admin:
        flash('Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        showtime = Showtime(
            movie_id=int(request.form['movie_id']),
            theater_id=int(request.form['theater_id']),
            show_datetime=datetime.strptime(request.form['show_datetime'], '%Y-%m-%dT%H:%M'),
            available_seats=int(request.form['available_seats']),
            price=float(request.form['price'])
        )
        
        db.session.add(showtime)
        db.session.commit()
        flash('Showtime added successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error adding showtime. Please try again.', 'error')
        print(f"Add showtime error: {str(e)}")
    
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)