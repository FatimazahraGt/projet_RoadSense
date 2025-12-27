import mysql.connector
import random
import uuid

# Configuration de la base de données
db_config = {
    'user': 'root',
    # 'password': 'root', # Pas de mot de passe localement
    'host': 'localhost',
    'database': 'roadsense',
}

def seed_data():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        # Coordonnées approximatives de Casablanca pour l'exemple
        base_lat = 33.5731
        base_lon = -7.5898

        damages_to_insert = []
        for _ in range(5):  # Insérer 5 dommages fictifs
            lat = base_lat + random.uniform(-0.01, 0.01)
            lon = base_lon + random.uniform(-0.01, 0.01)
            score = random.randint(30, 95)
            
            priorite = "FAIBLE"
            if score >= 75: priorite = "CRITIQUE"
            elif score >= 50: priorite = "HAUTE"
            elif score >= 25: priorite = "MOYENNE"
            
            damage_type = random.choice(["pothole", "crack", "open_manhole"])
            
            damages_to_insert.append((
                str(uuid.uuid4()), # image_id
                score,
                priorite,
                damage_type,
                0.95, # confidence
                random.randint(1, 3), # severity
                priorite, # priority (doublon dans le schema actuel mais nécessaire)
                lat,
                lon
            ))

        sql = """
            INSERT INTO damages 
            (image_id, score, priorite, damage_type, confidence, severity, priority, latitude, longitude) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.executemany(sql, damages_to_insert)
        conn.commit()
        
        print(f"succès : {cursor.rowcount} dommages insérés !")
        
        cursor.close()
        conn.close()

    except Exception as e:
        print(f"Erreur : {e}")

if __name__ == "__main__":
    seed_data()
