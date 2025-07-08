# fix_db.py
import sqlite3

DB_NAME = "student_analyzer.db"  # Make sure this matches your config.constants.DB_NAME

# Connect to your database
conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()

# Drop the problematic 'results' table
print("Dropping 'results' table...")
cur.execute("DROP TABLE IF EXISTS results")

# Close and save changes
conn.commit()
conn.close()
print("Done! Now restart your app.")
