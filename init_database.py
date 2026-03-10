from app import app, db
from models import User, Movie, Theater, Showtime, Booking
from datetime import datetime, timedelta
from sqlalchemy import text

def init_database():
    with app.app_context():
        try:
            print("Checking existing tables...")
            
            # Drop tables in reverse order of dependencies
            print("Dropping existing tables...")
            db.session.execute(text('DROP TABLE IF EXISTS bookings CASCADE'))
            db.session.execute(text('DROP TABLE IF EXISTS showtimes CASCADE'))
            db.session.execute(text('DROP TABLE IF EXISTS theaters CASCADE'))
            db.session.execute(text('DROP TABLE IF EXISTS movies CASCADE'))
            db.session.execute(text('DROP TABLE IF EXISTS users CASCADE'))
            
            db.session.commit()
            print("All existing tables dropped successfully!")
            
        except Exception as e:
            print(f"Error dropping tables: {e}")
            db.session.rollback()

        print("Creating all tables...")
        db.create_all()
        
        print("Adding sample data...")
        
        try:
            # Create admin user
            admin = User(username='admin', email='admin@ticketease.com', is_admin=True)
            admin.set_password('admin123')
            db.session.add(admin)
            
            # Create regular user
            user1 = User(username='user', email='user@ticketease.com', is_admin=False)
            user1.set_password('user123')
            db.session.add(user1)
            
            db.session.commit()
            print("Users created successfully!")
            
        except Exception as e:
            print(f"Error creating users: {e}")
            db.session.rollback()
            return

        try:
            # Sample theaters only (no movies - admin will add them)
            theaters = [
                Theater(name="Cineplex Downtown", location="123 Main St, City Center", total_seats=200),
                Theater(name="IMAX Theater", location="456 Oak Ave, Westside", total_seats=150),
                Theater(name="Starlight Cinema", location="789 Pine Rd, Eastside", total_seats=180),
            ]
            
            db.session.add_all(theaters)
            db.session.commit()
            print("Theaters created successfully!")
            
        except Exception as e:
            print(f"Error creating theaters: {e}")
            db.session.rollback()
            return

        print("\n" + "="*50)
        print("DATABASE INITIALIZED SUCCESSFULLY!")
        print("="*50)
        print("\nTest Credentials:")
        print("Admin Login:")
        print("  Username: admin")
        print("  Password: admin123")
        print("\nUser Login:")
        print("  Username: user")
        print("  Password: user123")
        print("\nNote: No movies added. Admin must add movies first.")
        print("\nAccess the application at: http://localhost:5000")

if __name__ == '__main__':
    init_database()