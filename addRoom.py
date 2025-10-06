import sqlite3

db_path = "server.db"

def add_room(room_name: str):
    """Adiciona uma nova sala ao banco de dados."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Rooms (room_name) VALUES (?)", (room_name,))
        conn.commit()
        conn.close()

        print(f"✅ Sala '{room_name}' adicionada com sucesso!")

    except Exception as e:
        print(f"⚠️ Erro ao adicionar a sala: {e}")

add_room("CT Room 1")
