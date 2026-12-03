
# Import the escape function to protect HTML output
from markupsafe import escape

# Get input from the user
message = input("Enter a message: ")

# Demonstrate unsafe HTML construction
unsafe_output = "<p>" + message + "</p>"

# Display the unsafe HTML as plain text
print("Insecure HTML:", unsafe_output)

# Escape the user input to prevent HTML interpretation
secure_output = "<p>" + str(escape(message)) + "</p>"

# Display the protected HTML
print("Secure HTML:", secure_output)
