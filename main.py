import os
import requests
import random
from gtts import gTTS
from moviepy.editor import VideoFileClip, AudioFileClip
import google.generativeai as genai
from dotenv import load_dotenv

# --- CONFIGURACIÓN ---
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")

if not PEXELS_API_KEY:
    print("❌ ERROR: Falta la PEXELS_API_KEY en el archivo .env")
    exit()

genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')

def descargar_video_pexels(query, nombre_archivo="temp_video.mp4"):
    """ Busca un video en Pexels relacionado con el tema y lo descarga """
    print(f"🌍 Buscando video de stock sobre: '{query}'...")
    
    headers = {'Authorization': PEXELS_API_KEY}
    url = f"https://api.pexels.com/videos/search?query={query}&per_page=5&orientation=portrait"
    
    try:
        response = requests.get(url, headers=headers)
        data = response.json()
        
        if not data.get('videos'):
            print("⚠️ No se encontraron videos. Usando fallback...")
            return False
            
        # Elegimos un video al azar de los resultados
        video_data = random.choice(data['videos'])
        video_files = video_data['video_files']
        
        # Buscamos la mejor calidad HD pero ligera
        link_descarga = next((v['link'] for v in video_files if v['width'] >= 720), video_files[0]['link'])
        
        # Descargar
        print(f"⬇️ Descargando video ID: {video_data['id']}...")
        video_bytes = requests.get(link_descarga).content
        with open(nombre_archivo, 'wb') as f:
            f.write(video_bytes)
        return True
        
    except Exception as e:
        print(f"❌ Error descargando de Pexels: {e}")
        return False

def generar_guion_corto(producto, nicho):
    print("🧠 Escribiendo guion...")
    prompt = f"""
    Eres un experto en TikTok. Escribe una frase polémica o curiosa de máximo 10 palabras para vender un producto de {nicho} llamado {producto}.
    Ejemplo: "¿Sabías que esta planta derrite grasa mientras duermes?"
    Salida: SOLO EL TEXTO.
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip().replace('"', '')
    except:
        return f"Descubre el secreto de {producto} hoy mismo."

def crear_anuncio_autonomo(producto_nombre, nicho):
    print(f"\n🏭 PROCESANDO: {producto_nombre} ({nicho})")
    
    # 1. CONSEGUIR MATERIAL VISUAL (Autónomo)
    # Usamos palabras clave del nicho para buscar el video
    if not descargar_video_pexels(nicho, "temp_stock.mp4"):
        print("❌ Saltando producto por falta de video.")
        return

    # 2. GUION
    texto_guion = generar_guion_corto(producto_nombre, nicho)
    print(f"📝 Guion: {texto_guion}")
    
    # 3. VOZ
    print("🔊 Generando voz...")
    tts = gTTS(text=texto_guion, lang='es')
    tts.save("temp_voz.mp3")
    
    # 4. EDICIÓN
    print("🎬 Renderizando...")
    try:
        clip_video = VideoFileClip("temp_stock.mp4").subclip(0, 8) # 8 segundos
        clip_audio = AudioFileClip("temp_voz.mp3")
        
        # Mezcla final
        video_final = clip_video.set_audio(clip_audio)
        
        # Nombre único
        nombre_salida = f"VIDEO_{producto_nombre.replace(' ', '_').upper()}.mp4"
        video_final.write_videofile(nombre_salida, fps=24, verbose=False, logger=None)
        
        print(f"✅ VIDEO LISTO: {nombre_salida}")
        
        # Limpieza
        clip_video.close()
        clip_audio.close()
        os.remove("temp_stock.mp4")
        os.remove("temp_voz.mp3")
        
        return nombre_salida

    except Exception as e:
        print(f"⚠️ Error en edición: {e}")
        return None

# --- PRUEBA RÁPIDA (Si ejecutas este archivo directo) ---
if __name__ == "__main__":
    # Prueba con algo difícil para ver si la IA encuentra videos
    crear_anuncio_autonomo("Dog Training Brain", "Cute Dogs")