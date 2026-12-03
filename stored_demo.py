
# Import SQLite for database operations
import sqlite3

# Import escape to protect HTML output
from markupsafe import escape

# Create a temporary demonstration database
conn = sqlite3.connect(":memory:")

# Create a table for fictional tasks
conn.execute("""
    CREATE TABLE demo_tasks (
        description TEXT
    )
""")

# Get a task description from the user
description = input("Enter a task description: ")

# Store the description in the database
conn.execute(
    "INSERT INTO demo_tasks VALUES (?)",
    (description,)
)

# Save the changes
conn.commit()

# Retrieve the stored description
task = conn.execute(
    "SELECT description FROM demo_tasks"
).fetchone()

# Construct HTML without escaping the stored description
unsafe_output = "<p>" + task[0] + "</p>"

# Display the unsafe HTML as plain text
print("Insecure HTML:", unsafe_output)

# Escape the stored description before displaying it
secure_output = "<p>" + str(escape(task[0])) + "</p>"

# Display the protected HTML
print("Secure HTML:", secure_output)

# Close the database connection
conn.close()
