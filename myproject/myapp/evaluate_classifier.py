import tensorflow as tf
import os
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np

IMG_SIZE = (224, 224)
BATCH_SIZE = 32

test_dir = r"C:\Users\YASWANTH\OneDrive\Desktop\messi\yaswanth\datasets\classification\test"
train_dir = r"C:\Users\YASWANTH\OneDrive\Desktop\messi\yaswanth\datasets\classification\train"

# Get class names in same order as training
CLASS_NAMES = sorted([
    d for d in os.listdir(train_dir)
    if os.path.isdir(os.path.join(train_dir, d))
])

# Load test data
test_gen = tf.keras.preprocessing.image.ImageDataGenerator(rescale=1./255)
test_data = test_gen.flow_from_directory(
    test_dir,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    classes=CLASS_NAMES,
    class_mode="categorical",
    shuffle=False
)

# Load trained model
model_path = os.path.join(os.path.dirname(__file__), "detection", "model", "traffic_sign_classifier.keras")

if not os.path.exists(model_path):
    print(f"Model not found at {model_path}. Please train the model first using train_classifier.py")
else:
    model = tf.keras.models.load_model(model_path)
    print(f"Model loaded from {model_path}")
    
    # Evaluate on test set
    print("\n===== EVALUATING ON TEST SET =====")
    test_loss, test_accuracy = model.evaluate(test_data)
    print(f"Test Loss: {test_loss:.4f}")
    print(f"Test Accuracy: {test_accuracy:.4f}")
    
    # Get predictions for detailed metrics
    print("\n===== GENERATING PREDICTIONS =====")
    predictions = model.predict(test_data)
    predicted_classes = np.argmax(predictions, axis=1)
    true_classes = test_data.classes
    
    # Classification report
    print("\n===== CLASSIFICATION REPORT =====")
    report = classification_report(
        true_classes,
        predicted_classes,
        target_names=CLASS_NAMES,
        zero_division=0
    )
    print(report)
    
    # Save report to file
    report_path = os.path.join(os.path.dirname(__file__), "evaluation_report.txt")
    with open(report_path, 'w') as f:
        f.write(f"Test Loss: {test_loss:.4f}\n")
        f.write(f"Test Accuracy: {test_accuracy:.4f}\n\n")
        f.write(report)
    print(f"\nEvaluation report saved to {report_path}")
