import os
import subprocess # Para ejecutar comandos (FFmpeg)
import uuid       # Para crear nombres de archivo únicos
import requests   # Para descargar
from flask import Flask, request, jsonify, send_file

app = Flask(__name__)

# Directorio temporal para los archivos
TEMP_DIR = "/tmp"

@app.route('/create-video', methods=['POST'])
def create_video():
    # 1. Obtener los datos del JSON que envía n8n
    try:
        data = request.json
        image_url = data['image_url']
        audio_url = data['audio_url']
        text = data['text']
    except Exception as e:
        return jsonify({"error": "Faltan datos: 'image_url', 'audio_url', o 'text'", "details": str(e)}), 400

    # 2. Generar nombres de archivo únicos
    job_id = str(uuid.uuid4())
    image_path = os.path.join(TEMP_DIR, f"{job_id}_image.jpg")
    audio_path = os.path.join(TEMP_DIR, f"{job_id}_audio.mp3")
    output_path = os.path.join(TEMP_DIR, f"{job_id}_output.mp4")

    try:
        # 3. Descargar los archivos
        img_data = requests.get(image_url).content
        with open(image_path, 'wb') as f:
            f.write(img_data)

        audio_data = requests.get(audio_url).content
        with open(audio_path, 'wb') as f:
            f.write(audio_data)

        # 4. ¡Aquí está el comando FFmpeg!
        # Este comando añade texto (drawtext) y el audio,
        # y corta el video a la duración del audio.
        # Usamos la fuente que instalamos en el Dockerfile.
        
        # Filtro de texto: centrado y en la parte inferior
        text_filter = (
            f"drawtext="
            f"text='{text}':"  # ¡Cuidado con comillas en el texto!
            f"fontfile=/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf:"
            f"fontcolor=white:fontsize=48:box=1:boxcolor=black@0.5:boxborderw=5:"
            f"x=(w-text_w)/2:y=h-(text_h*2)" # Posición: centrado, abajo
        )

        ffmpeg_command = [
            'ffmpeg',
            '-loop', '1',             # Repetir la imagen
            '-i', image_path,         # Input 1: Imagen
            '-i', audio_path,         # Input 2: Audio
            '-vf', text_filter,       # Aplicar el filtro de texto
            '-c:v', 'libx264',        # Códec de video
            '-c:a', 'aac',            # Códec de audio
            '-pix_fmt', 'yuv420p',    # Formato para compatibilidad web
            '-shortest',              # Terminar cuando el audio termine
            output_path               # Archivo de salida
        ]
        
        # Ejecutar el comando
        subprocess.run(ffmpeg_command, check=True)

        # 5. Devolver el archivo de video creado
        return send_file(
            output_path,
            mimetype='video/mp4',
            as_attachment=True,
            download_name='video_generado.mp4'
        )

    except subprocess.CalledProcessError as e:
        return jsonify({"error": "FFmpeg falló", "details": str(e)}), 500
    except Exception as e:
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500
    
    finally:
        # 6. Limpiar archivos temporales (incluso si falla)
        if os.path.exists(image_path):
            os.remove(image_path)
        if os.path.exists(audio_path):
            os.remove(audio_path)
        if os.path.exists(output_path):
            os.remove(output_path)

if __name__ == '__main__':
    # Esto es solo para pruebas locales, gunicorn lo maneja en producción
    app.run(host='0.0.0.0', port=5000)