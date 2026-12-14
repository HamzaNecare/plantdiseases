import os
import json
import tensorflow as tf
from tensorflow.keras.preprocessing import image_dataset_from_directory
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping


BATCH_SIZE = 32
IMG_SIZE = (224, 224)
EPOCHS = 10
DATASET_DIR = "plant diseases dataset"

def build_model(num_classes):
    inputs = tf.keras.Input(shape=(224, 224, 3))
    
    
    x = tf.keras.layers.Rescaling(1./127.5, offset=-1)(inputs)
    
    base_model = MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights='imagenet')
    base_model.trainable = False 
    
    x = base_model(x, training=False)
    x = GlobalAveragePooling2D()(x)
    x = Dropout(0.2)(x)
    outputs = Dense(num_classes, activation='softmax')(x)
    
    model = tf.keras.Model(inputs, outputs)
    
    
    lr_schedule = tf.keras.optimizers.schedules.ExponentialDecay(
        initial_learning_rate=1e-3,
        decay_steps=10000,
        decay_rate=0.9
    )
    optimizer = tf.keras.optimizers.Adam(learning_rate=lr_schedule)
    
    model.compile(optimizer=optimizer, loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    return model

def main():
    train_dir = os.path.join(DATASET_DIR, 'train')
    valid_dir = os.path.join(DATASET_DIR, 'valid')
    
    print("Veriler Yükleniyor...")
    train_dataset = image_dataset_from_directory(
        train_dir,
        shuffle=True,
        batch_size=BATCH_SIZE,
        image_size=IMG_SIZE
    )
    
    validation_dataset = image_dataset_from_directory(
        valid_dir,
        shuffle=True,
        batch_size=BATCH_SIZE,
        image_size=IMG_SIZE
    )

    class_names = train_dataset.class_names
    num_classes = len(class_names)
    print(f"Toplam {num_classes} sınıf bulundu.")
    
    
    with open('classes.json', 'w') as f:
        json.dump(class_names, f)
        
    print("Model inşa ediliyor...")
    model = build_model(num_classes)
    
    # performans iyileştirmeleri
    AUTOTUNE = tf.data.AUTOTUNE
    train_dataset = train_dataset.prefetch(buffer_size=AUTOTUNE)
    validation_dataset = validation_dataset.prefetch(buffer_size=AUTOTUNE)

    
    checkpoint = ModelCheckpoint("best_model.h5", monitor='val_accuracy', save_best_only=True, mode='max', verbose=1)
    early_stopping = EarlyStopping(monitor='val_accuracy', patience=3, restore_best_weights=True, verbose=1)

    print("Eğitim başlıyor...")
    history = model.fit(
        train_dataset,
        validation_data=validation_dataset,
        epochs=EPOCHS,
        callbacks=[checkpoint, early_stopping]
    )

    print("Eğitim tamamlandı! En iyi model 'best_model.h5' olarak kaydedildi.")

if __name__ == '__main__':
    # daha temiz bir çıktı için uyarıları temizler
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
    main()
