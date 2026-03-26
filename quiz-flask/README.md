# Quiz Master

A complete online quiz application built with Flask, SQLite, and Bootstrap 5.

## Features

- User registration and authentication
- Multiple quiz categories
- Quiz timer with auto-submit
- Score calculation and leaderboard
- Badge/achievement system
- Admin panel for managing quizzes
- Responsive design with Bootstrap 5
- Real-time form validation

## Tech Stack

- **Backend**: Flask 3.0, Flask-Login, Flask-SQLAlchemy
- **Database**: SQLite
- **Frontend**: Bootstrap 5, JavaScript
- **Security**: Werkzeug password hashing

## Quick Start

### 1. Install Dependencies

```bash
cd quiz-flask
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

The app will start at `http://localhost:5000`

### 3. Seed Sample Data (Optional)

```bash
python seed_db.py
```

This creates sample quizzes and badges.

## Default Admin Account

- **Email**: admin@quiz.com
- **Password**: admin123

## Project Structure

```
quiz-flask/
├── app.py              # Main application
├── config.py           # Configuration
├── models.py           # Database models
├── seed_db.py          # Database seeder
├── requirements.txt    # Dependencies
├── routes/
│   ├── auth.py         # Authentication routes
│   ├── user.py          # User routes
│   ├── quiz.py          # Quiz routes
│   └── admin.py        # Admin routes
├── templates/           # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── dashboard.html
│   ├── quiz.html
│   ├── result.html
│   ├── leaderboard.html
│   ├── admin/
│   └── ...
└── static/
    ├── css/style.css
    └── js/
        ├── main.js
        └── quiz.js
```

## Routes Overview

### Public
- `/` - Home page
- `/auth/login` - Login
- `/auth/register` - Register

### User (Authenticated)
- `/user/dashboard` - User dashboard
- `/user/history` - Quiz history
- `/user/leaderboard` - Rankings
- `/user/badges` - User badges
- `/quiz/` - Browse quizzes
- `/quiz/<id>` - Take quiz

### Admin
- `/admin/` - Admin dashboard
- `/admin/users` - Manage users
- `/admin/quizzes` - Manage quizzes
- `/admin/analytics` - View analytics

## Security Features

- Password hashing with Werkzeug
- Login protection with Flask-Login
- Input validation on all forms
- Role-based access control (admin)
- Session security

## License

MIT License
