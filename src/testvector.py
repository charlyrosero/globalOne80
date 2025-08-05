import psycopg2
import numpy as np
from pgvector.psycopg2 import register_vector

# Conectar a PostgreSQL
conn = psycopg2.connect(
    dbname="postgres",
    user="root",
    password="r00t",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()

# Registrar pgvector
register_vector(cursor)

# Simulamos embeddings con NumPy (normalmente los generas con un modelo de ML)
embedding1 = np.array([0.1, 0.2, 0.3])
embedding2 = np.array([0.4, 0.5, 0.6])

# Insertar datos
cursor.execute("INSERT INTO embeddings (description, embedding) VALUES (%s, %s)", 
               ("Ejemplo 1", embedding1.tolist()))
cursor.execute("INSERT INTO embeddings (description, embedding) VALUES (%s, %s)", 
               ("Ejemplo 2", embedding2.tolist()))

conn.commit()
cursor.close()
conn.close()
