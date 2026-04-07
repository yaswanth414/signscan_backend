import argparse
import tensorflow as tf
import matplotlib.pyplot as plt
import os

IMG_SIZE = (224, 224)
BATCH_SIZE = 32

# Use project-relative dataset paths so script works inside this repo
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
train_dir = os.path.join(BASE_DIR, "datasets", "classification", "train")
valid_dir = os.path.join(BASE_DIR, "datasets", "classification", "valid")
test_dir = os.path.join(BASE_DIR, "datasets", "classification", "test")

# ===== STEP 3: FORCE SAME CLASS ORDER =====
CLASS_NAMES = sorted([
    d for d in os.listdir(train_dir)
    if os.path.isdir(os.path.join(train_dir, d))
]) if os.path.exists(train_dir) else []

NUM_CLASSES = len(CLASS_NAMES)
print("Total classes:", NUM_CLASSES)
print("Classes:", CLASS_NAMES)

# Allow quick runs via command-line
parser = argparse.ArgumentParser()
parser.add_argument('--epochs', type=int, default=15, help='Number of training epochs')
parser.add_argument('--batch-size', type=int, default=BATCH_SIZE, help='Batch size')
args = parser.parse_args()
EPOCHS = args.epochs
BATCH_SIZE = args.batch_size

# ===== DATA GENERATORS =====
train_gen = tf.keras.preprocessing.image.ImageDataGenerator(
    rescale=1.0 / 255,
    rotation_range=15,
    zoom_range=0.2,
    horizontal_flip=True
)

valid_gen = tf.keras.preprocessing.image.ImageDataGenerator(rescale=1.0 / 255)
test_gen = tf.keras.preprocessing.image.ImageDataGenerator(rescale=1.0 / 255)

train_data = train_gen.flow_from_directory(
    train_dir,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    classes=CLASS_NAMES,
    class_mode="categorical"
)

valid_data = valid_gen.flow_from_directory(
    valid_dir,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    classes=CLASS_NAMES,
    class_mode="categorical"
)

test_data = test_gen.flow_from_directory(
    test_dir,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    classes=CLASS_NAMES,
    class_mode="categorical",
    shuffle=False
)

# ===== MODEL =====
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model

base_model = MobileNetV2(
    weights="imagenet",
    include_top=False,
    input_shape=(224, 224, 3)
)

base_model.trainable = False

x = base_model.output
x = GlobalAveragePooling2D()(x)
x = Dense(128, activation="relu")(x)
x = Dropout(0.5)(x)
output = Dense(NUM_CLASSES, activation="softmax")(x)

model = Model(inputs=base_model.input, outputs=output)

model.compile(
    optimizer="adam",
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

# ===== TRAIN =====
# Prepare model save/checkpoint path and callbacks so partial training is preserved
save_dir = os.path.join(BASE_DIR, "detection", "model")
os.makedirs(save_dir, exist_ok=True)
model_filename = "traffic_sign_classifier.keras"
save_path = os.path.join(save_dir, model_filename)

from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping
checkpoint = ModelCheckpoint(save_path, monitor='val_accuracy', save_best_only=True)
early = EarlyStopping(monitor='val_accuracy', patience=5, restore_best_weights=True)

history = model.fit(
    train_data,
    validation_data=valid_data,
    epochs=EPOCHS,
    callbacks=[checkpoint, early]
)

# ===== PLOT =====
plt.plot(history.history.get("accuracy", []), label="train")
plt.plot(history.history.get("val_accuracy", []), label="val")
plt.legend()

# Prefer native Keras format (.keras).
model_path = save_path

try:
    model.save(model_path)
    print(f"Model saved successfully to {model_path}")
except PermissionError as e:
    print(f"PermissionError saving model to {model_path}: {e}")
    fallback_path = os.path.join(os.path.dirname(__file__), "traffic_sign_classifier.keras")
    try:
        model.save(fallback_path)
        print(f"Model saved to fallback path: {fallback_path}")
    except Exception as e2:
        print(f"Failed to save model to fallback path: {e2}")

# Save training plot
plot_path = os.path.join(os.path.dirname(__file__), "training_plot.png")
try:
    plt.savefig(plot_path)
    plt.close()
    print(f"Training plot saved to {plot_path}")
except Exception as e:
    print(f"Failed to save training plot: {e}")
    print(f"Training plot saved to {plot_path}")
except Exception as e:
    print(f"Failed to save training plot: {e}")
