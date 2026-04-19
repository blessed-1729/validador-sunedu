from flask import Flask, render_template, request, send_file
import cv2
import numpy as np
from PIL import Image
from rembg import remove
import io
import os

app = Flask(__name__)

# Crear carpeta temporal si no existe
if not os.path.exists('uploads'):
    os.makedirs('uploads')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/procesar', methods=['POST'])
def procesar():
    if 'foto' not in request.files:
        return "No hay archivo", 400
    
    file = request.files['foto']
    # Capturar el nombre que el usuario quiere
    nombre_usuario = request.form.get('nombre_archivo', 'foto_sunedu').strip()
    if not nombre_usuario:
        nombre_usuario = "foto_sunedu"

    # 1. Procesar eliminación de fondo con IA
    input_data = file.read()
    output_data = remove(input_data)
    
    # 2. Reemplazar transparencia por blanco puro (RGB 255,255,255)
    img_pil = Image.open(io.BytesIO(output_data)).convert("RGBA")
    fondo_blanco = Image.new("RGBA", img_pil.size, (255, 255, 255))
    combined = Image.alpha_composite(fondo_blanco, img_pil).convert("RGB")

    # 3. Redimensionar a medidas estrictas de SUNEDU (240x288)
    final_img = combined.resize((240, 288), Image.Resampling.LANCZOS)

    # 4. Guardar con metadatos de 300 DPI
    img_io = io.BytesIO()
    # Calidad 85 para asegurar peso entre 4kb y 50kb
    final_img.save(img_io, 'JPEG', dpi=(300, 300), quality=85)
    img_io.seek(0)

    return send_file(
        img_io, 
        mimetype='image/jpeg', 
        as_attachment=True, 
        download_name=f"{nombre_usuario}.jpg"
    )

if __name__ == '__main__':
    # El host 0.0.0.0 es mejor para cuando lo subas a internet
    app.run(debug=True, host='0.0.0.0', port=5000)