import os
import json
import numpy as np
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from PIL import Image
import tensorflow as tf

app = Flask(__name__)

app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

MODEL_PATH = 'best_model.h5'
CLASSES_PATH = 'classes.json'

model = None
class_names = []

def load_environment():
    global model, class_names
    if os.path.exists(CLASSES_PATH):
        with open(CLASSES_PATH, 'r') as f:
            class_names = json.load(f)
    if os.path.exists(MODEL_PATH):
        try:
            model = tf.keras.models.load_model(MODEL_PATH)
            print("Model loaded successfully.")
        except Exception as e:
            print(f"Error loading model: {e}")

load_environment()

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_image(image_path):
    
    img = Image.open(image_path).convert('RGB')
    img = img.resize((224, 224))
    img_array = np.array(img)
    
    img_array = np.expand_dims(img_array, axis=0) 
    return img_array

@app.route('/')
def index():
    return render_template('index.html', model_loaded=(model is not None))

@app.route('/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({'error': 'Sunucuda eğitilmiş model bulunamadı. Lütfen önce "python train.py" ile modeli eğitin.'}), 500

    if 'file' not in request.files:
        return jsonify({'error': 'Lütfen bir dosya seçin.'}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Seçili dosya yok.'}), 400
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            
            img_array = process_image(filepath)
            predictions = model.predict(img_array)
            predicted_class_index = np.argmax(predictions[0])
            confidence = float(predictions[0][predicted_class_index])
            
            predicted_class_name = class_names[predicted_class_index]
            
            
            
            formatted_name = predicted_class_name.replace('___', ' - ').replace('_', ' ')
            
            return jsonify({
                'success': True,
                'class': formatted_name,
                'confidence': round(confidence * 100, 2)
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
        finally:
            
            if os.path.exists(filepath):
                os.remove(filepath)
                
    return jsonify({'error': 'Geçersiz dosya uzantısı.'}), 400

if __name__ == '__main__':
    print("Flask Server Başlatılıyor... http://127.0.0.1:5000")
    app.run(debug=True)
