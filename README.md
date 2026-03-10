Here’s a **clean README.md** based on your **actual project structure**, with **no emojis or icons**, ready to paste into GitHub.

---

# Movie Ticket Booking System

The Movie Ticket Booking System is a web-based application developed using Flask and PostgreSQL. It allows users to browse movies, view showtimes, and book tickets online. The system also provides administrative functionality for managing movies and showtimes.

This project demonstrates the implementation of a full-stack web application using Python, Flask, SQLAlchemy, and PostgreSQL for database management.

---

## Features

### User Features

* User registration and login
* Browse available movies
* View upcoming showtimes
* Book movie tickets
* Update existing bookings
* Cancel bookings
* View booking history through the dashboard

### Admin Features

* Add new movies
* Update movie information
* Delete movies
* Manage showtimes
* Monitor available seats for each show

### System Features

* Secure authentication using Flask-Login
* Database integration with PostgreSQL
* CRUD operations for movies and bookings
* Seat availability management
* REST API endpoint for retrieving movies

---

## Technologies Used

Backend

* Python
* Flask

Database

* PostgreSQL

ORM

* SQLAlchemy

Authentication

* Flask-Login

Frontend

* HTML
* CSS
* JavaScript (Jinja templating)

---

## Project Structure

```
MOVIE TICKET BOOKING SYSTEM
│
├── __pycache__/
├── .vscode/
│
├── static/
│   ├── images/
│   └── style.css
│
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── home.html
│   ├── login.html
│   └── register.html
│
├── app.py
├── init_database.py
├── models.py
├── requirements.txt
└── README.md
```

---

## Installation and Setup

### 1. Clone the Repository

```
git clone https://github.com/YOUR_USERNAME/Movie-Ticket-Booking-System.git
cd Movie-Ticket-Booking-System
```

---

### 2. Create a Virtual Environment

```
python -m venv venv
```

Activate the environment:

Windows

```
venv\Scripts\activate
```

Mac/Linux

```
source venv/bin/activate
```

---

### 3. Install Dependencies

```
pip install -r requirements.txt
```

---

### 4. Configure PostgreSQL Database

Create a PostgreSQL database named:

```
movie_booking
```

Update the database connection string in **app.py** if necessary:

```
postgresql://postgres:yourpassword@localhost:5432/movie_booking
```

---

### 5. Initialize the Database

Run the database initialization script:

```
python init_database.py
```

This will create all required tables for the application.

---

### 6. Run the Application

```
python app.py
```

The application will run at:

```
http://127.0.0.1:5000
```

---

## API Endpoint

### Get All Movies

```
GET /api/movies
```

Returns all movie records in JSON format.

---

## Database Models

The application uses the following main models:

* User
* Movie
* Theater
* Showtime
* Booking

These models manage user authentication, movie details, theater information, showtimes, and ticket bookings.

---

## Future Improvements

* Payment gateway integration
* Graphical seat selection system
* Email confirmation for bookings
* Movie reviews and ratings
* Advanced admin analytics dashboard
