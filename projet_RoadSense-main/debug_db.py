import mysql.connector

try:
    conn = mysql.connector.connect(
        database="roadsense",
        user="root",
        # password="root",  # Try without password
        host="localhost",
        port="3306"
    )
    cursor = conn.cursor()
    
    print("Listing tables:")
    cursor.execute("SHOW TABLES")
    for (table_name,) in cursor:
        print(f"- {table_name}")
        
    print("\nDescribing 'damages' table:")
    try:
        cursor.execute("DESCRIBE damages")
        columns = [column[0] for column in cursor.fetchall()]
        print(f"Columns: {columns}")
        
        cursor.execute("SELECT * FROM damages LIMIT 5")
        print("Rows sample:", cursor.fetchall())
    except Exception as e:
        print(f"Error describing damages: {e}")

    conn.close()
except Exception as e:
    print(f"DB Connection Error: {e}")
