#!/usr/bin/env python
"""
Prediction Utility for Traffic Sign Classifier
Predicts traffic sign classes from images
"""

import tensorflow as tf
import numpy as np
import os
import argparse
from PIL import Image
import matplotlib.pyplot as plt

IMG_SIZE = (224, 224)

# Get class names
train_dir = r"C:\Users\YASWANTH\OneDrive\Desktop\messi\yaswanth\datasets\classification\train"
CLASS_NAMES = sorted([
    d for d in os.listdir(train_dir)
    if os.path.isdir(os.path.join(train_dir, d))
])

MODEL_PATH = os.path.join(os.path.dirname(__file__), "detection", "model", "traffic_sign_classifier.keras")


def load_model():
    """Load the trained model"""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}. Please train the model first.")
    return tf.keras.models.load_model(MODEL_PATH)


def preprocess_image(image_path):
    """Load and preprocess an image for prediction"""
    img = Image.open(image_path).convert('RGB')
    img = img.resize(IMG_SIZE)
    img_array = np.array(img) / 255.0
    return np.expand_dims(img_array, axis=0), img


def predict_single(model, image_path, top_k=5):
    """Predict on a single image"""
    img_array, img = preprocess_image(image_path)
    
    # Get predictions
    predictions = model.predict(img_array, verbose=0)
    pred_class = np.argmax(predictions[0])
    confidence = predictions[0][pred_class]
    
    # Get top K predictions
    top_k_indices = np.argsort(predictions[0])[-top_k:][::-1]
    
    print("\n" + "=" * 60)
    print(f"Prediction for: {os.path.basename(image_path)}")
    print("=" * 60)
    print(f"\n✅ Predicted Class: {CLASS_NAMES[pred_class]}")
    print(f"📊 Confidence: {confidence * 100:.2f}%")
    
    print(f"\n🔝 Top {top_k} Predictions:")
    print("-" * 60)
    for idx, class_idx in enumerate(top_k_indices, 1):
        class_name = CLASS_NAMES[class_idx]
        conf = predictions[0][class_idx] * 100
        bar = "█" * int(conf / 2) + "░" * (50 - int(conf / 2))
        print(f"{idx}. {class_name:<40} {conf:>6.2f}% {bar}")
    print("=" * 60)
    
    return CLASS_NAMES[pred_class], confidence, top_k_indices


def predict_directory(model, directory_path):
    """Predict on all images in a directory"""
    image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.gif')
    image_files = [f for f in os.listdir(directory_path) 
                   if f.lower().endswith(image_extensions)]
    
    if not image_files:
        print(f"❌ No image files found in {directory_path}")
        return
    
    results = []
    print(f"\n🔄 Processing {len(image_files)} images from {directory_path}")
    print("=" * 60)
    
    for image_file in image_files:
        image_path = os.path.join(directory_path, image_file)
        try:
            pred_class, confidence, _ = predict_single(model, image_path)
            results.append({
                'filename': image_file,
                'predicted_class': pred_class,
                'confidence': confidence
            })
        except Exception as e:
            print(f"❌ Error processing {image_file}: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    for result in results:
        status = "✅" if result['confidence'] > 0.8 else "⚠️"
        print(f"{status} {result['filename']:<40} -> {result['predicted_class']:<30} ({result['confidence']*100:.2f}%)")
    
    avg_confidence = np.mean([r['confidence'] for r in results])
    print(f"\n📊 Average Confidence: {avg_confidence*100:.2f}%")
    print("=" * 60)


def visualize_prediction(model, image_path, save_path=None):
    """Visualize prediction with the image"""
    img_array, img = preprocess_image(image_path)
    predictions = model.predict(img_array, verbose=0)
    pred_class = np.argmax(predictions[0])
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Show image
    axes[0].imshow(img)
    axes[0].set_title(f"Predicted: {CLASS_NAMES[pred_class]}\nConfidence: {predictions[0][pred_class]*100:.2f}%")
    axes[0].axis('off')
    
    # Show top 10 predictions
    top_10_indices = np.argsort(predictions[0])[-10:][::-1]
    top_10_probs = predictions[0][top_10_indices]
    top_10_classes = [CLASS_NAMES[i] for i in top_10_indices]
    
    axes[1].barh(range(len(top_10_classes)), top_10_probs * 100)
    axes[1].set_yticks(range(len(top_10_classes)))
    axes[1].set_yticklabels(top_10_classes, fontsize=9)
    axes[1].set_xlabel('Confidence (%)')
    axes[1].set_title('Top 10 Predictions')
    axes[1].invert_yaxis()
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✅ Visualization saved to {save_path}")
    
    plt.show()


def main():
    parser = argparse.ArgumentParser(
        description="Traffic Sign Classifier - Prediction Utility",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python predict.py --image path/to/image.jpg
  python predict.py --image image.jpg --visualize
  python predict.py --directory path/to/images/
  python predict.py --image image.jpg --save-viz output.png
        """
    )
    
    parser.add_argument('--image', help='Path to a single image file')
    parser.add_argument('--directory', help='Path to directory of images')
    parser.add_argument('--visualize', action='store_true', help='Show visualization (single image only)')
    parser.add_argument('--save-viz', help='Save visualization to file (single image only)')
    parser.add_argument('--top-k', type=int, default=5, help='Show top K predictions (default: 5)')
    
    args = parser.parse_args()
    
    if not args.image and not args.directory:
        parser.print_help()
        return 1
    
    try:
        print("Loading model...")
        model = load_model()
        print("✅ Model loaded successfully\n")
        
        if args.image:
            if not os.path.exists(args.image):
                print(f"❌ Image file not found: {args.image}")
                return 1
            
            predict_single(model, args.image, top_k=args.top_k)
            
            if args.visualize or args.save_viz:
                visualize_prediction(model, args.image, save_path=args.save_viz)
        
        elif args.directory:
            if not os.path.isdir(args.directory):
                print(f"❌ Directory not found: {args.directory}")
                return 1
            
            predict_directory(model, args.directory)
        
        return 0
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
