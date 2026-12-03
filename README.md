
# TaskHub - Insecure Version

## Description

TaskHub is a web-based task management application developed using Python, Flask, HTML, JavaScript and SQLite3.

This branch contains educational comparisons of common web application vulnerabilities.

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

- Register an account (Password must be a minimum of 10 characters)
- Login and logout
- Create tasks
- Edit tasks
- Delete tasks
- Mark tasks as complete or incomplete

## Security Demonstrations

The application includes educational comparisons of:

- SQL Injection
- Reflected XSS
- DOM-Based XSS
- Stored XSS
- Sensitive Data Exposure

These comparisons illustrate insecure coding practices
and their mitigations without executing attacks.

## Database

The insecure branch uses taskhub_insecure.db.

