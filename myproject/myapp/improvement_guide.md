# Traffic Sign Classifier - Model Improvement Guide

## 📊 Current Model Performance

**Overall Accuracy: 81.97%**

### ✅ Well-Performing Classes (F1-score > 0.95)
- **Stop**: 99% (F1: 0.99)
- **Speed limit 100**: 99% (F1: 0.99)
- **No entry**: 98% (F1: 0.98)
- **No stopping or standing**: 98% (F1: 0.98)
- **Petrol pump**: 98% (F1: 0.98)
- **Restriction ends**: 97% (F1: 0.97)
- **Axle load limit**: 97% (F1: 0.97)

### ⚠️ Classes Needing Improvement (F1-score < 0.70)
1. **Side road right**: 45% (F1: 0.45)
2. **T intersection**: 54% (F1: 0.54)
3. **Right hand curve**: 56% (F1: 0.56)
4. **Steep ascent**: 62% (F1: 0.62)
5. **Dangerous dip**: 65% (F1: 0.65)
6. **Loose gravel**: 85% (F1: 0.85) - Actually good, keep as reference

---

## 🎯 Strategies to Improve Model Performance

### 1. **Data Augmentation** (Quick Fix)
Enhance the training data with more transformations:

```python
# In train_classifier.py
train_gen = tf.keras.preprocessing.image.ImageDataGenerator(
    rescale=1./255,
    rotation_range=25,          # Increase from 15
    zoom_range=0.3,             # Increase from 0.2
    horizontal_flip=True,
    vertical_flip=False,        # Add perspective
    shear_range=0.2,            # Add shearing
    brightness_range=[0.8, 1.2], # Vary brightness
    width_shift_range=0.2,      # Shift left/right
    height_shift_range=0.2      # Shift up/down
)
```

### 2. **Collect More Data** (Most Effective)
- **Weak classes** (side road right, T intersection): Collect 2-3x more images
- Use real-world images from various angles, lighting, and weather conditions
- Focus on similar-looking signs to reduce confusion

Example data collection targets:
- Side road right: Current ~100 images → Target 300+
- T intersection: Current ~105 images → Target 300+
- Right hand curve: Current ~149 images → Target 300+

### 3. **Use Better Base Models** (Higher Accuracy)

Replace MobileNetV2 with more powerful alternatives:

```python
# Option A: EfficientNetB2 (Better accuracy, slightly slower)
from tensorflow.keras.applications import EfficientNetB2
base_model = EfficientNetB2(
    weights="imagenet",
    include_top=False,
    input_shape=(260, 260, 3)
)
IMG_SIZE = (260, 260)

# Option B: ResNet50 (Very accurate, slower)
from tensorflow.keras.applications import ResNet50
base_model = ResNet50(
    weights="imagenet",
    include_top=False,
    input_shape=(224, 224, 3)
)

# Option C: DenseNet121 (Excellent, balanced)
from tensorflow.keras.applications import DenseNet121
base_model = DenseNet121(
    weights="imagenet",
    include_top=False,
    input_shape=(224, 224, 3)
)
```

### 4. **Fine-tune the Model** (Moderate Training)

Unfreeze some base model layers for better adaptation:

```python
# After initial training
base_model.trainable = True

# Only fine-tune the last few layers (more stable)
for layer in base_model.layers[:-30]:
    layer.trainable = False

# Compile with lower learning rate
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

# Train with more epochs
history = model.fit(
    train_data,
    validation_data=valid_data,
    epochs=30,  # More epochs for fine-tuning
    callbacks=[
        tf.keras.callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=5,
            restore_best_weights=True
        )
    ]
)
```

### 5. **Ensemble Methods** (Advanced)

Train multiple models and combine predictions:

```python
def ensemble_predict(image_path, models):
    """Average predictions from multiple models"""
    img_array, _ = preprocess_image(image_path)
    
    predictions = []
    for model in models:
        pred = model.predict(img_array, verbose=0)
        predictions.append(pred[0])
    
    # Average all predictions
    ensemble_pred = np.mean(predictions, axis=0)
    return np.argmax(ensemble_pred), np.max(ensemble_pred)
```

### 6. **Class Weights** (Handle Imbalance)

If classes have different numbers of images:

```python
from sklearn.utils.class_weight import compute_class_weight

class_weights = compute_class_weight(
    'balanced',
    classes=np.unique(train_data.classes),
    y=train_data.classes
)

history = model.fit(
    train_data,
    validation_data=valid_data,
    epochs=15,
    class_weight=class_weights  # Penalize misclassification of underrepresented classes
)
```

### 7. **Learning Rate Scheduling** (Better Convergence)

```python
def lr_scheduler(epoch, lr):
    if epoch < 5:
        return lr
    else:
        return lr * 0.95

callback = tf.keras.callbacks.LearningRateScheduler(lr_scheduler)

model.fit(
    train_data,
    validation_data=valid_data,
    epochs=20,
    callbacks=[callback]
)
```

### 8. **Batch Normalization & Dropout** (Regularization)

Enhance the model architecture:

```python
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, BatchNormalization

x = base_model.output
x = GlobalAveragePooling2D()(x)
x = BatchNormalization()(x)
x = Dense(256, activation="relu")(x)  # Increase from 128
x = Dropout(0.6)(x)  # Increase from 0.5
x = Dense(128, activation="relu")(x)  # Add extra layer
x = Dropout(0.4)(x)
output = Dense(NUM_CLASSES, activation="softmax")(x)
```

---

## 📈 Recommended Improvement Plan

### Phase 1: Quick Improvements (1-2 days)
1. **Enhanced Data Augmentation** (10% improvement expected)
   - Add more aggressive augmentation strategies
   - Use `mixup` augmentation technique

2. **Increase Epochs** (5% improvement)
   - Train from 15 to 25 epochs
   - Use early stopping to prevent overfitting

### Phase 2: Model Improvements (2-3 days)
1. **Switch to EfficientNet** (5-10% improvement)
   - Better feature extraction
   - Similar computational cost

2. **Fine-tuning** (5-8% improvement)
   - Unfreeze last 30-40 layers
   - Train with lower learning rate

### Phase 3: Data Collection (1-2 weeks)
1. **Focus on weak classes** 
   - Collect real-world images
   - Vary angles, lighting, weather
   - Balance dataset: aim for 150-200 images per class minimum

### Phase 4: Validation
1. **Test with new data**
2. **Deploy to production**
3. **Monitor real-world performance**

---

## 🔧 Implementation Examples

### Using EfficientNet with Augmentation

```python
import tensorflow as tf
from tensorflow.keras.applications import EfficientNetB2

IMG_SIZE = (260, 260)
BATCH_SIZE = 32

# Enhanced augmentation
train_gen = tf.keras.preprocessing.image.ImageDataGenerator(
    rescale=1./255,
    rotation_range=30,
    zoom_range=0.3,
    horizontal_flip=True,
    shear_range=0.3,
    brightness_range=[0.7, 1.3],
    width_shift_range=0.2,
    height_shift_range=0.2,
    fill_mode='nearest'
)

# Load data
train_data = train_gen.flow_from_directory(
    train_dir,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    classes=CLASS_NAMES,
    class_mode="categorical"
)

# Better base model
base_model = EfficientNetB2(
    weights="imagenet",
    include_top=False,
    input_shape=(260, 260, 3)
)
base_model.trainable = False

# Improved architecture
x = base_model.output
x = tf.keras.layers.GlobalAveragePooling2D()(x)
x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.Dense(256, activation="relu")(x)
x = tf.keras.layers.Dropout(0.6)(x)
x = tf.keras.layers.Dense(128, activation="relu")(x)
x = tf.keras.layers.Dropout(0.4)(x)
output = tf.keras.layers.Dense(NUM_CLASSES, activation="softmax")(x)

model = tf.keras.models.Model(inputs=base_model.input, outputs=output)

# Compile with better optimizer settings
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

# Train with callbacks
model.fit(
    train_data,
    validation_data=valid_data,
    epochs=20,
    callbacks=[
        tf.keras.callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=3,
            restore_best_weights=True
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=2,
            min_lr=1e-7
        )
    ]
)
```

---

## 📊 Expected Improvements

| Strategy | Expected Gain | Effort |
|----------|---------------|--------|
| Enhanced Augmentation | +3-5% | Low |
| More Epochs + Early Stopping | +2-3% | Low |
| EfficientNet | +5-10% | Medium |
| Fine-tuning | +5-8% | Medium |
| Better Data Collection | +10-15% | High |
| Ensemble (3 models) | +5-7% | High |
| **Combined (all)** | **+20-30%** | **Very High** |

---

## 🚀 Next Steps

1. **Run improved training**: Update `train_classifier.py` with enhancements
2. **Evaluate results**: Compare metrics before/after
3. **Focus on weak classes**: Collect more targeted data
4. **Deploy best model**: Update Django views with best performing version

**Estimated timeline to reach 90%+ accuracy: 2-3 weeks with data collection**
