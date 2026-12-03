
# Import the password hashing function
from werkzeug.security import generate_password_hash

# Create a fictional password for demonstration purposes
password = "ExamplePassword123"

# Illustrate how an unprotected password would appear
insecure_password = password

# Generate a secure hash of the fictional password
secure_password = generate_password_hash(password)

# Display the fictional plaintext example
print("Insecure password example:", insecure_password)

# Display the securely hashed password
print("Secure password example:", secure_password)
