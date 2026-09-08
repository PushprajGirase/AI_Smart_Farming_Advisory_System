"""
🐛 Pest Detection Model Training Script
=========================================
Train a CNN (MobileNetV2) model for plant disease detection
using the PlantVillage dataset.

Prerequisites:
  1. Download PlantVillage dataset from:
     https://www.kaggle.com/datasets/emmarex/plantdisease
  2. Extract to: dataset/PlantVillage/
  3. Run: python train_pest_model.py

Expected structure:
  dataset/
  └── PlantVillage/
      ├── Apple___Apple_scab/
      ├── Apple___Black_rot/
      ├── Apple___healthy/
      ├── Tomato___Late_blight/
      └── ...
"""
import os
import sys
import json
import numpy as np

# Check for TensorFlow
try:
    import tensorflow as tf
    from tensorflow.keras.applications import MobileNetV2
    from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
    from tensorflow.keras.models import Model
    from tensorflow.keras.preprocessing.image import ImageDataGenerator
    from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
    print(f"✅ TensorFlow {tf.__version__} loaded")
except ImportError:
    print("❌ TensorFlow not installed. Install with: pip install tensorflow")
    sys.exit(1)


# ---- Configuration ----
DATASET_DIR = os.path.join('dataset', 'PlantVillage')
MODEL_SAVE_PATH = os.path.join('models', 'pest_model.h5')
CLASSES_SAVE_PATH = os.path.join('models', 'pest_classes.txt')
IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS_PHASE1 = 5   # Train only new layers
EPOCHS_PHASE2 = 10  # Fine-tune with base model


def check_dataset():
    """Verify dataset exists"""
    if not os.path.exists(DATASET_DIR):
        print(f"\n❌ Dataset not found at: {DATASET_DIR}")
        print("\nTo download the dataset:")
        print("1. Go to: https://www.kaggle.com/datasets/emmarex/plantdisease")
        print("2. Download and extract to: dataset/PlantVillage/")
        print("3. Run this script again")
        print(f"\nExpected folder structure:")
        print(f"  {DATASET_DIR}/")
        print(f"  ├── Apple___Apple_scab/")
        print(f"  ├── Apple___Black_rot/")
        print(f"  ├── Tomato___Late_blight/")
        print(f"  └── ...")
        return False
    
    # Count classes
    classes = [d for d in os.listdir(DATASET_DIR) 
               if os.path.isdir(os.path.join(DATASET_DIR, d))]
    if len(classes) < 2:
        print(f"❌ Not enough classes found. Found: {len(classes)}")
        return False
    
    print(f"✅ Dataset found: {len(classes)} classes")
    for cls in sorted(classes)[:5]:
        count = len(os.listdir(os.path.join(DATASET_DIR, cls)))
        print(f"   - {cls}: {count} images")
    if len(classes) > 5:
        print(f"   ... and {len(classes) - 5} more classes")
    
    return True


def create_data_generators():
    """Create training and validation data generators with augmentation"""
    print("\n📊 Creating data generators...")
    
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=30,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        vertical_flip=True,
        zoom_range=0.2,
        shear_range=0.1,
        brightness_range=[0.8, 1.2],
        fill_mode='nearest',
        validation_split=0.2
    )
    
    train_gen = train_datagen.flow_from_directory(
        DATASET_DIR,
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='training',
        shuffle=True
    )
    
    val_gen = train_datagen.flow_from_directory(
        DATASET_DIR,
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='validation',
        shuffle=False
    )
    
    print(f"   Training samples: {train_gen.samples}")
    print(f"   Validation samples: {val_gen.samples}")
    print(f"   Classes: {len(train_gen.class_indices)}")
    
    return train_gen, val_gen


def build_model(num_classes):
    """Build MobileNetV2 transfer learning model"""
    print(f"\n🏗️ Building model for {num_classes} classes...")
    
    # Load pre-trained MobileNetV2
    base_model = MobileNetV2(
        weights='imagenet',
        include_top=False,
        input_shape=(IMG_SIZE, IMG_SIZE, 3)
    )
    
    # Freeze base model
    base_model.trainable = False
    
    # Add classification head
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dense(256, activation='relu')(x)
    x = Dropout(0.5)(x)
    x = Dense(128, activation='relu')(x)
    x = Dropout(0.3)(x)
    predictions = Dense(num_classes, activation='softmax')(x)
    
    model = Model(inputs=base_model.input, outputs=predictions)
    
    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    total_params = model.count_params()
    trainable_params = sum(tf.keras.backend.count_params(w) for w in model.trainable_weights)
    print(f"   Total params: {total_params:,}")
    print(f"   Trainable params: {trainable_params:,}")
    
    return model, base_model


def train_model():
    """Main training pipeline"""
    print("\n🌾 Smart Farming - Pest Detection Model Training")
    print("=" * 55)
    
    # Step 1: Check dataset
    if not check_dataset():
        return
    
    # Step 2: Create data generators
    train_gen, val_gen = create_data_generators()
    num_classes = len(train_gen.class_indices)
    
    # Step 3: Build model
    model, base_model = build_model(num_classes)
    
    # Step 4: Callbacks
    os.makedirs('models', exist_ok=True)
    callbacks = [
        EarlyStopping(
            monitor='val_accuracy',
            patience=5,
            restore_best_weights=True,
            verbose=1
        ),
        ModelCheckpoint(
            MODEL_SAVE_PATH,
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1
        ),
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1
        )
    ]
    
    # Step 5: Phase 1 - Train new layers only
    print(f"\n📈 Phase 1: Training new layers ({EPOCHS_PHASE1} epochs)...")
    print("-" * 40)
    
    history1 = model.fit(
        train_gen,
        epochs=EPOCHS_PHASE1,
        validation_data=val_gen,
        callbacks=callbacks,
        verbose=1
    )
    
    # Step 6: Phase 2 - Fine-tune last 30 layers
    print(f"\n📈 Phase 2: Fine-tuning ({EPOCHS_PHASE2} epochs)...")
    print("-" * 40)
    
    base_model.trainable = True
    # Freeze all layers except last 30
    for layer in base_model.layers[:-30]:
        layer.trainable = False
    
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    history2 = model.fit(
        train_gen,
        epochs=EPOCHS_PHASE2,
        validation_data=val_gen,
        callbacks=callbacks,
        verbose=1
    )
    
    # Step 7: Save model and classes
    model.save(MODEL_SAVE_PATH)
    print(f"\n✅ Model saved to: {MODEL_SAVE_PATH}")
    
    # Save class names
    class_names = list(train_gen.class_indices.keys())
    with open(CLASSES_SAVE_PATH, 'w') as f:
        for name in class_names:
            f.write(name + '\n')
    print(f"✅ Class names saved to: {CLASSES_SAVE_PATH}")
    
    # Step 8: Print final results
    val_loss, val_acc = model.evaluate(val_gen, verbose=0)
    print(f"\n{'=' * 55}")
    print(f"🎯 Final Validation Accuracy: {val_acc:.2%}")
    print(f"📉 Final Validation Loss: {val_loss:.4f}")
    print(f"📦 Model size: {os.path.getsize(MODEL_SAVE_PATH) / 1024 / 1024:.1f} MB")
    print(f"🏷️ Classes: {num_classes}")
    print(f"{'=' * 55}")
    
    return model, history1, history2


if __name__ == '__main__':
    train_model()
