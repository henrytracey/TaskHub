
# TaskHub - Secure Version

## Description

TaskHub is a web-based task management application developed using Python, Flask, HTML and SQLite3.

The purpose of this project is to demonstrate secure application programming practices and compare secure and insecure coding approaches.

## Requirements

- Python 3
- Flask
- Web browser

## Installation

Create a virtual environment:

    python -m venv venv

Activate the virtual environment on Windows:

    .\venv\Scripts\Activate.ps1

Install Flask:

    pip install flask

## Running the Application

Run the following command:

    python app.py

Open the following address in a web browser:

    http://127.0.0.1:5000

The SQLite database is created automatically.

## Functionality

- Register an account (Password must be minimum of 10 characters)
- Login and logout
- View a personal dashboard
- Create tasks
- Edit tasks
- Delete tasks
- Mark tasks as complete or incomplete

## Security Features

- Parameterised SQL queries
- Password hashing
- Input validation
- HTML output escaping
- Session-based authentication
- Access control
- Generic error messages
- Security logging and monitoring

## Logging and Monitoring

Security events are recorded in security.log.

A security warning is generated when five failed login attempts occur for the same email address within five minutes.

## Database

The secure branch uses taskhub.db.

Database and log files are excluded from GitHub using .gitignore.

