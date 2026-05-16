# FreelanceHub 🚀

A full-featured freelance marketplace platform built with Flask, MySQL, and vanilla JavaScript.

## Features

- **User Authentication** — Register/Login with role selection (Client/Freelancer), password hashing, session management
- **Freelancer Features** — Profile, skills, portfolio, job applications, earnings dashboard, ratings
- **Client Features** — Post jobs, manage applications, hire freelancers, mark complete, give reviews
- **Admin Panel** — Dashboard with charts, manage users/jobs, payment overview, statistics
- **Real-time Messaging** — Inbox, conversations with AJAX polling
- **Notifications** — In-app notification system
- **Search & Filter** — Search jobs/freelancers, filter by skills, budget, category
- **Dark/Light Mode** — Persistent theme toggle
- **Responsive Design** — Mobile-first, works on all screen sizes

## Tech Stack

- **Backend**: Python Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF
- **Database**: MySQL (via PyMySQL)
- **Frontend**: HTML5, CSS3 (Flexbox/Grid), Vanilla JavaScript
- **Charts**: Chart.js

## Quick Start

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up MySQL

```sql
CREATE DATABASE freelancehub CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Or import the full schema:
```bash
mysql -u root -p < schema.sql
```

### 3. Configure database connection

Edit `config.py` or set environment variables:
```bash
set DB_HOST=localhost
set DB_USER=root
set DB_PASSWORD=yourpassword
set DB_NAME=freelancehub
```

### 4. Run the application

```bash
python app.py
```

Visit: http://localhost:5000

## Demo Accounts

| Role       | Email                      | Password  |
|------------|----------------------------|-----------|
| Admin      | admin@freelancehub.com     | admin123  |
| Freelancer | john@example.com           | admin123  |
| Client     | techcorp@example.com       | admin123  |

> Note: Demo accounts are seeded automatically on first run. Passwords above are for reference — the actual seeded accounts use placeholder hashes. Register new accounts for full functionality.

## Project Structure

```
freelancehub/
├── app.py                  # Entry point
├── extensions.py           # Flask extensions & app factory
├── models.py               # SQLAlchemy models
├── config.py               # Configuration
├── requirements.txt
├── schema.sql              # MySQL schema + sample data
├── routes/
│   ├── auth.py             # Register, login, logout
│   ├── main.py             # Landing, browse jobs/freelancers
│   ├── freelancer.py       # Freelancer dashboard & features
│   ├── client.py           # Client dashboard & features
│   ├── admin.py            # Admin panel
│   ├── messages.py         # Messaging system
│   └── api.py              # AJAX API endpoints
├── templates/
│   ├── base.html           # Base layout with navbar/footer
│   ├── index.html          # Landing page
│   ├── profile.html        # User profile
│   ├── notifications.html
│   ├── auth/               # Login, register
│   ├── jobs/               # Browse, detail
│   ├── freelancers/        # Browse freelancers
│   ├── freelancer/         # Freelancer dashboard pages
│   ├── client/             # Client dashboard pages
│   ├── admin/              # Admin panel pages
│   └── messages/           # Inbox, conversation
└── static/
    ├── css/
    │   ├── main.css         # Global styles, navbar, footer
    │   ├── components.css   # Reusable components
    │   ├── home.css         # Landing page styles
    │   ├── auth.css         # Auth pages
    │   ├── dashboard.css    # Dashboard styles
    │   └── messages.css     # Messaging styles
    ├── js/
    │   └── main.js          # Theme, dropdowns, search, animations
    ├── images/
    │   └── default_avatar.png
    └── uploads/
        ├── avatars/
        └── portfolio/
```

## Security Features

- CSRF protection on all forms (Flask-WTF)
- Password hashing (Werkzeug scrypt)
- SQL injection protection (SQLAlchemy ORM)
- Input validation server-side
- Session security (HttpOnly, SameSite cookies)
- Role-based access control

## Environment Variables

| Variable    | Default     | Description          |
|-------------|-------------|----------------------|
| DB_HOST     | localhost   | MySQL host           |
| DB_USER     | root        | MySQL username       |
| DB_PASSWORD | (empty)     | MySQL password       |
| DB_NAME     | freelancehub| Database name        |
| DB_PORT     | 3306        | MySQL port           |
| SECRET_KEY  | (default)   | Flask secret key     |
