import sqlite3
import pandas as pd
import time
from datetime import datetime
import os

# IMPORTAMOS TUS AGENTES REALES
# Nota: main.py debe tener la función crear_video_para_producto (la adaptaremos abajo)
# publisher.py debe tener la función subir_video_selenium
try:
    import main as picasso  # Tu creador de videos
    import publisher        # Tu robot de Selenium
except ImportError:
    print("⚠️ Advertencia: Asegúrate de que main.py y publisher.py están en la carpeta.")

class AntigravityCore:
    def __init__(self):
        print("🚀 INICIANDO SISTEMA ANTIGRAVITY CORE (MODO REAL)...")
        self.db_name = "imperio_digital.db"
        self.inicializar_db()

    def inicializar_db(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        # Tabla de Productos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT UNIQUE,
                nicho TEXT,
                estado TEXT DEFAULT 'PENDIENTE', 
                video_path TEXT,
                fecha_creacion DATETIME
            )
        ''')
        conn.commit()
        conn.close()

    def agente_hunter(self):
        """ Busca productos (Simulado por ahora) """
        print("\n🕵️ AGENTE HUNTER: Escaneando mercado...")
        nuevos = [
            ("Keto Meal Plan", "Salud"),
            ("Smart Blood Sugar", "Diabetes"),
            ("Home Doctor", "Survival")
        ]
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        for prod in nuevos:
            try:
                cursor.execute("INSERT INTO productos (nombre, nicho, fecha_creacion) VALUES (?, ?, ?)",
                               (prod[0], prod[1], datetime.now()))
            except:
                pass 
        conn.commit()
        conn.close()

    def agente_picasso(self):
        """ Crea los videos usando main.py """
        print("\n🎨 AGENTE PICASSO: Fabricando activos...")
        conn = sqlite3.connect(self.db_name)
        df = pd.read_sql_query("SELECT * FROM productos WHERE estado = 'PENDIENTE'", conn)
        
        for index, row in df.iterrows():
            print(f"   --> Renderizando: {row['nombre']}...")
            
            # Llamamos a tu IA (main.py)
            # Nota: Necesitaremos ajustar main.py ligeramente para que acepte argumentos,
            # pero por ahora usará la lógica por defecto.
            try:
                # Ejecutamos la función de tu script main.py
                picasso.crear_anuncio_automatico() 
                
                # Asumimos que el archivo se llama ANUNCIO_FINAL.mp4
                # Lo renombramos para que no se sobrescriba
                nombre_final = f"VIDEO_{row['nombre'].replace(' ', '_')}.mp4"
                
                if os.path.exists("ANUNCIO_FINAL.mp4"):
                    if os.path.exists(nombre_final):
                        os.remove(nombre_final)
                    os.rename("ANUNCIO_FINAL.mp4", nombre_final)
                    
                    cursor = conn.cursor()
                    cursor.execute("UPDATE productos SET estado = 'CREADO', video_path = ? WHERE id = ?", (nombre_final, row['id']))
                    conn.commit()
                    print(f"      ✅ Video guardado: {nombre_final}")
                else:
                    print("      ❌ Error: main.py no generó 'ANUNCIO_FINAL.mp4'")
                    
            except Exception as e:
                print(f"      ⚠️ Fallo en renderizado: {e}")
        conn.close()

    def agente_publisher(self):
        """ Sube los videos usando publisher.py """
        print("\n📡 AGENTE PUBLISHER: Iniciando subida...")
        conn = sqlite3.connect(self.db_name)
        df = pd.read_sql_query("SELECT * FROM productos WHERE estado = 'CREADO'", conn)
        
        if df.empty:
            print("   (Nada nuevo para subir)")
            return

        # Iniciamos el navegador UNA sola vez
        driver = publisher.iniciar_navegador_fantasma()
        
        for index, row in df.iterrows():
            video_a_subir = os.path.abspath(row['video_path'])
            print(f"   --> Subiendo {video_a_subir}...")
            
            try:
                publisher.subir_a_tiktok(driver, video_a_subir, f"Prueba {row['nombre']} #fyp")
                
                cursor = conn.cursor()
                cursor.execute("UPDATE productos SET estado = 'PUBLICADO' WHERE id = ?", (row['id'],))
                conn.commit()
                print("      🚀 ¡SUBIDO!")
                time.sleep(5) # Esperar entre subidas
            except Exception as e:
                print(f"      ❌ Fallo al subir: {e}")

        print("   Cerrando navegador...")
        driver.quit()
        conn.close()

    def run(self):
        self.agente_hunter()
        self.agente_picasso()
        self.agente_publisher()

if __name__ == "__main__":
    core = AntigravityCore()
    core.run()