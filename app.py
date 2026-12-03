
# Import Flask functions
from flask import Flask, render_template, request, redirect, session

# Import password hashing and verification functions
from werkzeug.security import generate_password_hash, check_password_hash

# Import secrets for generating a secure session key
import secrets

# Import SQLite for database operations
import sqlite3

# Import logging to record security events
import logging

# Import time to monitor failed login attempts
import time

# Create our Flask application
app = Flask(__name__)

# Generate a secret key to protect user sessions
app.secret_key = secrets.token_hex(32)


# LOGGING CONFIGURATION

# Configure the security log file
logging.basicConfig(
    filename="security.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Create a dictionary to track failed login attempts
failed_attempts = {}


# LOGIN MONITORING
def monitor_failed_login(email):

    # Get the current time
    current_time = time.time()

    # Create an anonymous identifier instead of logging the email
    account_id = email

    # Create a list if this account has no previous failed attempts
    if account_id not in failed_attempts:
        failed_attempts[account_id] = []

    # Remove attempts older than five minutes
    failed_attempts[account_id] = [
        attempt for attempt in failed_attempts[account_id]
        if current_time - attempt < 300
    ]

    # Record the current failed attempt
    failed_attempts[account_id].append(current_time)

    # Count the failed attempts
    attempt_count = len(failed_attempts[account_id])

    # Record a failed login without storing the password or email
    logging.warning("Failed login attempt")

    # Generate a warning after five failed attempts
    if attempt_count == 5:
        logging.warning(
            "SECURITY ALERT: Five failed login attempts "
            "for the same account within five minutes"
        )


# DATABASE CREATION
def create_database():

    # Connect to the database or create it if it doesn't exist
    conn = sqlite3.connect("taskhub.db")

    # Enable foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON")

    # Create a cursor to execute SQL commands
    cursor = conn.cursor()

    # Create the Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    # Create the Tasks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            task_id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # Save the database changes
    conn.commit()

    # Close the database connection
    conn.close()

    # Record that the database has been initialised
    logging.info("Database initialised successfully")

    # Display a confirmation message
    print("Database created successfully!")


# HOME PAGE
@app.route("/")
def home():

    # Check if the user is already logged in
    if "user_id" in session:
        return redirect("/dashboard")

    # Otherwise, redirect the user to the login page
    return redirect("/login")


# USER REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    # Check if the registration form has been submitted
    if request.method == "POST":

        # Get the information entered by the user
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Check that all fields have been completed
        if not name or not email or not password:
            return "All fields are required.", 400

        # Perform basic email validation
        if "@" not in email:
            return "Invalid email address.", 400

        # Check that the password is at least 10 characters
        if len(password) < 10:
            return "Password must be at least 10 characters.", 400

        # Securely hash the password
        password_hash = generate_password_hash(password)

        # Connect to the database
        conn = sqlite3.connect("taskhub.db")

        try:

            # Insert the user using a parameterised SQL query
            cursor = conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, password_hash)
            )

            # Save the new account
            conn.commit()

            # Record successful registration using the user ID
            logging.info(
                "Account registered successfully. User ID: %s",
                cursor.lastrowid
            )

        # Handle registration errors
        except sqlite3.IntegrityError:

            # Record the failed registration
            logging.warning("Account registration failed")

            return "Unable to register account.", 400

        # Always close the database connection
        finally:
            conn.close()

        # Redirect the user to the login page
        return redirect("/login")

    # Display the registration page
    return render_template("register.html")


# USER LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    # Check if the login form has been submitted
    if request.method == "POST":

        # Get the email and password entered by the user
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Connect to the database
        conn = sqlite3.connect("taskhub.db")

        # Find the user using a parameterised SQL query
        user = conn.execute(
            "SELECT user_id, name, password_hash FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        # Close the database connection
        conn.close()

        # Check if the user exists and their password is correct
        if user and check_password_hash(user[2], password):

            # Clear any previous session information
            session.clear()

            # Store the logged-in user's ID and name
            session["user_id"] = user[0]
            session["name"] = user[1]

            # Record the successful login
            logging.info("Successful login. User ID: %s", user[0])

            # Reset failed login attempts for this account
            failed_attempts.pop(email, None)

            # Redirect the user to their dashboard
            return redirect("/dashboard")

        # Record and monitor the failed login attempt
        monitor_failed_login(email)

        # Display a generic error message if login fails
        return "Invalid email or password.", 401

    # Display the login page
    return render_template("login.html")


# USER LOGOUT
@app.route("/logout")
def logout():

    # Check if the user was logged in
    if "user_id" in session:

        # Record the logout event
        logging.info("User logged out. User ID: %s", session["user_id"])

    # Remove the logged-in user's session information
    session.clear()

    # Redirect the user back to the login page
    return redirect("/login")


# USER DASHBOARD
@app.route("/dashboard")
def dashboard():

    # Check if the user is logged in
    if "user_id" not in session:
        return redirect("/login")

    # Get the logged-in user's ID
    user_id = session["user_id"]

    # Connect to the database
    conn = sqlite3.connect("taskhub.db")

    # Retrieve only the tasks belonging to the logged-in user
    tasks = conn.execute(
        "SELECT task_id, title, description, completed FROM tasks WHERE user_id = ?",
        (user_id,)
    ).fetchall()

    # Close the database connection
    conn.close()

    # Display the dashboard with the user's name and tasks
    return render_template(
        "dashboard.html",
        name=session["name"],
        tasks=tasks
    )


# CREATE TASK
@app.route("/add_task", methods=["POST"])
def add_task():

    # Check that the user is logged in
    if "user_id" not in session:
        return redirect("/login")

    # Get the logged-in user's ID
    user_id = session["user_id"]

    # Get the title and description from the form
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()

    # Make sure the task has a title
    if not title:
        return "Task title is required.", 400

    # Connect to the database
    conn = sqlite3.connect("taskhub.db")

    try:

        # Enable foreign key constraints
        conn.execute("PRAGMA foreign_keys = ON")

        # Insert the new task using a parameterised SQL query
        cursor = conn.execute(
            "INSERT INTO tasks (user_id, title, description, completed) VALUES (?, ?, ?, ?)",
            (user_id, title, description, 0)
        )

        # Save the new task
        conn.commit()

        # Record the task creation
        logging.info(
            "Task created. User ID: %s, Task ID: %s",
            user_id, cursor.lastrowid
        )

    # Handle database errors
    except sqlite3.Error:

        # Record the error without exposing database details
        logging.error("Task creation failed")

        return "Unable to create task.", 500

    # Always close the database connection
    finally:
        conn.close()

    # Redirect the user back to the dashboard
    return redirect("/dashboard")


# EDIT TASK
@app.route("/edit_task/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):

    # Check that the user is logged in
    if "user_id" not in session:
        return redirect("/login")

    # Get the logged-in user's ID
    user_id = session["user_id"]

    # Connect to the database
    conn = sqlite3.connect("taskhub.db")

    try:

        # Find the task and check that it belongs to the user
        task = conn.execute(
            "SELECT task_id, title, description FROM tasks WHERE task_id = ? AND user_id = ?",
            (task_id, user_id)
        ).fetchone()

        # Return an error if the task is unavailable to the user
        if not task:

            # Record the unsuccessful task access
            logging.warning(
                "Task access denied or task missing. User ID: %s",
                user_id
            )

            return "Task not found.", 404

        # Check if the edit form has been submitted
        if request.method == "POST":

            # Get the updated title and description
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()

            # Make sure the title is not empty
            if not title:
                return "Task title is required.", 400

            # Update the task using a parameterised SQL query
            conn.execute(
                "UPDATE tasks SET title = ?, description = ? WHERE task_id = ? AND user_id = ?",
                (title, description, task_id, user_id)
            )

            # Save the changes
            conn.commit()

            # Record the task update
            logging.info(
                "Task edited. User ID: %s, Task ID: %s",
                user_id, task_id
            )

            # Return the user to the dashboard
            return redirect("/dashboard")

        # Display the edit page
        return render_template("edit_task.html", task=task)

    # Handle database errors
    except sqlite3.Error:

        # Record the error
        logging.error("Task editing failed")

        return "Unable to edit task.", 500

    # Always close the database connection
    finally:
        conn.close()


# DELETE TASK
@app.route("/delete_task/<int:task_id>", methods=["POST"])
def delete_task(task_id):

    # Check that the user is logged in
    if "user_id" not in session:
        return redirect("/login")

    # Get the logged-in user's ID
    user_id = session["user_id"]

    # Connect to the database
    conn = sqlite3.connect("taskhub.db")

    try:

        # Delete the task only if it belongs to the logged-in user
        cursor = conn.execute(
            "DELETE FROM tasks WHERE task_id = ? AND user_id = ?",
            (task_id, user_id)
        )

        # Check if a task was actually deleted
        if cursor.rowcount == 0:

            # Record the unsuccessful deletion attempt
            logging.warning(
                "Task deletion denied or task missing. User ID: %s",
                user_id
            )

            return "Task not found.", 404

        # Save the database changes
        conn.commit()

        # Record the task deletion
        logging.info(
            "Task deleted. User ID: %s, Task ID: %s",
            user_id, task_id
        )

    # Handle database errors
    except sqlite3.Error:

        # Record the error
        logging.error("Task deletion failed")

        return "Unable to delete task.", 500

    # Always close the database connection
    finally:
        conn.close()

    # Return the user to the dashboard
    return redirect("/dashboard")


# UPDATE TASK COMPLETION STATUS
@app.route("/complete_task/<int:task_id>", methods=["POST"])
def complete_task(task_id):

    # Check that the user is logged in
    if "user_id" not in session:
        return redirect("/login")

    # Get the logged-in user's ID
    user_id = session["user_id"]

    # Connect to the database
    conn = sqlite3.connect("taskhub.db")

    try:

        # Switch the task between complete and incomplete
        cursor = conn.execute(
            "UPDATE tasks SET completed = 1 - completed WHERE task_id = ? AND user_id = ?",
            (task_id, user_id)
        )

        # Check that a task was actually updated
        if cursor.rowcount == 0:

            # Record the unsuccessful update attempt
            logging.warning(
                "Task status update denied or task missing. User ID: %s",
                user_id
            )

            return "Task not found.", 404

        # Save the updated completion status
        conn.commit()

        # Record the completion status update
        logging.info(
            "Task status updated. User ID: %s, Task ID: %s",
            user_id, task_id
        )

    # Handle database errors
    except sqlite3.Error:

        # Record the error
        logging.error("Task status update failed")

        return "Unable to update task.", 500

    # Always close the database connection
    finally:
        conn.close()

    # Return the user to the dashboard
    return redirect("/dashboard")


# START THE APPLICATION
if __name__ == "__main__":

    # Create the database before starting the website
    create_database()

    # Record that the application has started
    logging.info("TaskHub application started")

    # Run the Flask application locally
    app.run()
