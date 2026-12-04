
# Import the Python automated testing framework
import unittest

# Import tools for creating a temporary testing directory
import tempfile
import os

# Import the TaskHub application and database function
from app import app, create_database


# Create the automated testing class
class TaskHubTests(unittest.TestCase):

    # Run this function before each test
    def setUp(self):

        # Remember the original working directory
        self.original_directory = os.getcwd()

        # Create a temporary directory for testing
        self.test_directory = tempfile.TemporaryDirectory()

        # Change to the temporary directory
        os.chdir(self.test_directory.name)

        # Enable Flask testing mode
        app.config["TESTING"] = True

        # Create a Flask test client
        self.client = app.test_client()

        # Create a fresh testing database
        create_database()

        # Register a fictional test account
        self.client.post("/register", data={
            "name": "Automated Test User",
            "email": "automated@example.com",
            "password": "TestPassword123"
        })


    # Run this function after each test
    def tearDown(self):

        # Disable Flask testing mode
        app.config["TESTING"] = False

        # Return to the original directory
        os.chdir(self.original_directory)

        # Delete the temporary testing directory
        self.test_directory.cleanup()


    # Helper function to log in
    def login(self):

        # Submit valid login credentials
        return self.client.post("/login", data={
            "email": "automated@example.com",
            "password": "TestPassword123"
        }, follow_redirects=True)


    # Helper function to create a task
    def create_task(self):

        # Submit a fictional task
        return self.client.post("/add_task", data={
            "title": "Test Task",
            "description": "Automated testing description"
        }, follow_redirects=True)


    # TEST 1 - Valid registration
    def test_registration(self):

        # Register another fictional account
        response = self.client.post("/register", data={
            "name": "Second Test User",
            "email": "second@example.com",
            "password": "TestPassword123"
        })

        # Check that registration redirects to login
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/login")


    # TEST 2 - Invalid registration
    def test_invalid_registration(self):

        # Attempt to register using an invalid email
        response = self.client.post("/register", data={
            "name": "Invalid User",
            "email": "invalidemail",
            "password": "TestPassword123"
        })

        # Check that registration is rejected
        self.assertEqual(response.status_code, 400)


    # TEST 3 - Successful login
    def test_login(self):

        # Log in using valid credentials
        response = self.login()

        # Check that the dashboard is displayed
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Welcome, Automated Test User", response.data)


    # TEST 4 - Incorrect password
    def test_invalid_login(self):

        # Attempt to log in using an incorrect password
        response = self.client.post("/login", data={
            "email": "automated@example.com",
            "password": "IncorrectPassword"
        })

        # Check that login is rejected
        self.assertEqual(response.status_code, 401)


    # TEST 5 - Unauthorised dashboard access
    def test_dashboard_access(self):

        # Attempt to access the dashboard without logging in
        response = self.client.get("/dashboard")

        # Check that the user is redirected to login
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/login")


    # TEST 6 - Task creation
    def test_create_task(self):

        # Log in before creating a task
        self.login()

        # Create a task
        response = self.create_task()

        # Check that the task appears on the dashboard
        self.assertIn(b"Test Task", response.data)


    # TEST 7 - Task editing
    def test_edit_task(self):

        # Log in and create a task
        self.login()
        self.create_task()

        # Update the task
        response = self.client.post("/edit_task/1", data={
            "title": "Updated Task",
            "description": "Updated description"
        }, follow_redirects=True)

        # Check that the updated task is displayed
        self.assertIn(b"Updated Task", response.data)


    # TEST 8 - Task deletion
    def test_delete_task(self):

        # Log in and create a task
        self.login()
        self.create_task()

        # Delete the task
        response = self.client.post(
            "/delete_task/1",
            follow_redirects=True
        )

        # Check that the task no longer appears
        self.assertNotIn(b"Test Task", response.data)
        self.assertIn(b"No tasks yet.", response.data)


    # TEST 9 - Task completion
    def test_complete_task(self):

        # Log in and create a task
        self.login()
        self.create_task()

        # Mark the task as complete
        response = self.client.post(
            "/complete_task/1",
            follow_redirects=True
        )

        # Check that the task status is completed
        self.assertIn(b"Status: Completed", response.data)


    # TEST 10 - Logout
    def test_logout(self):

        # Log in before testing logout
        self.login()

        # Log out
        response = self.client.get("/logout")

        # Check that logout redirects to login
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/login")

        # Attempt to access the protected dashboard
        response = self.client.get("/dashboard")

        # Check that access is prevented
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/login")


# Run all automated tests
if __name__ == "__main__":

    unittest.main(verbosity=2)
