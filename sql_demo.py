
# Import SQLite
import sqlite3

# Create a temporary database in memory
conn = sqlite3.connect(":memory:")

# Create a demonstration table
conn.execute("""
    CREATE TABLE demo_tasks (
        title TEXT
    )
""")

# Insert fictional task information
conn.execute(
    "INSERT INTO demo_tasks VALUES (?)",
    ("Complete Assignment",)
)

# Get a task title from the user
title = input("Enter a task title: ")

# Demonstrate unsafe SQL construction
unsafe_query = "SELECT * FROM demo_tasks WHERE title = '" + title + "'"

# Display the unsafe query without executing it
print("Insecure query:", unsafe_query)

# Create a secure parameterised query
secure_query = "SELECT * FROM demo_tasks WHERE title = ?"

# Execute the secure query
results = conn.execute(secure_query, (title,)).fetchall()

# Display the secure results
print("Secure results:", results)

# Close the temporary database
conn.close()
