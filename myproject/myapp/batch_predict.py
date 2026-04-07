#!/usr/bin/env python
"""
Advanced Prediction Utility with Batch Processing
Includes visualization, statistics, and detailed analysis
"""

import tensorflow as tf
import numpy as np
import os
import csv
from datetime import datetime
from pathlib import Path
from PIL import Image
import json

IMG_SIZE = (224, 224)

# Get class names
train_dir = r"C:\Users\YASWANTH\OneDrive\Desktop\messi\yaswanth\datasets\classification\train"
CLASS_NAMES = sorted([
    d for d in os.listdir(train_dir)
    if os.path.isdir(os.path.join(train_dir, d))
])

MODEL_PATH = os.path.join(os.path.dirname(__file__), "detection", "model", "traffic_sign_classifier.keras")


class TrafficSignPredictor:
    """Advanced traffic sign predictor with batch processing"""
    
    def __init__(self):
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load the trained model"""
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model not found at {MODEL_PATH}")
        self.model = tf.keras.models.load_model(MODEL_PATH)
        print(f"✅ Model loaded: {MODEL_PATH}")
    
    def predict_image(self, image_path, top_k=5):
        """Predict on single image"""
        img = Image.open(image_path).convert('RGB')
        img = img.resize(IMG_SIZE)
        img_array = np.array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        
        predictions = self.model.predict(img_array, verbose=0)
        pred_class = np.argmax(predictions[0])
        confidence = predictions[0][pred_class]
        
        # Get top K
        top_k_indices = np.argsort(predictions[0])[-top_k:][::-1]
        top_k_results = [
            {
                'class': CLASS_NAMES[idx],
                'confidence': float(predictions[0][idx])
            }
            for idx in top_k_indices
        ]
        
        return {
            'filename': os.path.basename(image_path),
            'predicted_class': CLASS_NAMES[pred_class],
            'confidence': float(confidence),
            'top_k': top_k_results,
            'all_predictions': {CLASS_NAMES[i]: float(predictions[0][i]) 
                               for i in range(len(CLASS_NAMES))}
        }
    
    def batch_predict(self, directory, output_csv=None):
        """Predict on directory of images and save results"""
        image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.gif')
        image_files = sorted([
            f for f in os.listdir(directory) 
            if f.lower().endswith(image_extensions)
        ])
        
        if not image_files:
            print(f"No images found in {directory}")
            return []
        
        results = []
        print(f"Processing {len(image_files)} images...\n")
        
        for idx, image_file in enumerate(image_files, 1):
            image_path = os.path.join(directory, image_file)
            try:
                result = self.predict_image(image_path)
                results.append(result)
                
                status = "✅" if result['confidence'] > 0.8 else "⚠️"
                print(f"[{idx}/{len(image_files)}] {status} {image_file:<40} "
                      f"→ {result['predicted_class']:<30} ({result['confidence']*100:.2f}%)")
            
            except Exception as e:
                print(f"[{idx}/{len(image_files)}] ❌ {image_file}: {e}")
        
        # Save results if requested
        if output_csv and results:
            self.save_results_csv(results, output_csv)
        
        return results
    
    def save_results_csv(self, results, output_path):
        """Save prediction results to CSV"""
        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(
                f, 
                fieldnames=['filename', 'predicted_class', 'confidence', 'top_5']
            )
            writer.writeheader()
            
            for result in results:
                top_5_str = ' | '.join([
                    f"{p['class']}: {p['confidence']:.2%}"
                    for p in result['top_k'][:5]
                ])
                writer.writerow({
                    'filename': result['filename'],
                    'predicted_class': result['predicted_class'],
                    'confidence': f"{result['confidence']:.4f}",
                    'top_5': top_5_str
                })
        
        print(f"\n✅ Results saved to {output_path}")
    
    def save_results_json(self, results, output_path):
        """Save prediction results to JSON"""
        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Results saved to {output_path}")
    
    def get_statistics(self, results):
        """Generate statistics from batch predictions"""
        if not results:
            return None
        
        confidences = [r['confidence'] for r in results]
        class_counts = {}
        
        for result in results:
            cls = result['predicted_class']
            class_counts[cls] = class_counts.get(cls, 0) + 1
        
        stats = {
            'total_predictions': len(results),
            'avg_confidence': float(np.mean(confidences)),
            'min_confidence': float(np.min(confidences)),
            'max_confidence': float(np.max(confidences)),
            'std_confidence': float(np.std(confidences)),
            'high_confidence_count': sum(1 for c in confidences if c > 0.8),
            'high_confidence_pct': sum(1 for c in confidences if c > 0.8) / len(results) * 100,
            'class_distribution': class_counts,
            'top_classes': sorted(class_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        }
        
        return stats
    
    def print_statistics(self, stats):
        """Print formatted statistics"""
        print("\n" + "=" * 70)
        print("BATCH PREDICTION STATISTICS")
        print("=" * 70)
        print(f"Total Predictions: {stats['total_predictions']}")
        print(f"Average Confidence: {stats['avg_confidence']:.2%}")
        print(f"Confidence Range: {stats['min_confidence']:.2%} - {stats['max_confidence']:.2%}")
        print(f"Std Dev: {stats['std_confidence']:.4f}")
        print(f"High Confidence (>80%): {stats['high_confidence_count']} ({stats['high_confidence_pct']:.1f}%)")
        
        print(f"\nTop Predicted Classes:")
        for cls, count in stats['top_classes']:
            pct = (count / stats['total_predictions']) * 100
            bar = "█" * int(pct / 2) + "░" * (50 - int(pct / 2))
            print(f"  {cls:<30} {count:>3} ({pct:>5.1f}%) {bar}")
        
        print("=" * 70)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Advanced Traffic Sign Predictor with Batch Processing"
    )
    parser.add_argument('--directory', required=True, help='Directory with images to predict')
    parser.add_argument('--csv-output', help='Save results to CSV file')
    parser.add_argument('--json-output', help='Save results to JSON file')
    parser.add_argument('--stats', action='store_true', help='Show statistics')
    
    args = parser.parse_args()
    
    try:
        predictor = TrafficSignPredictor()
        
        # Run batch prediction
        results = predictor.batch_predict(args.directory)
        
        if not results:
            return 1
        
        # Save results
        if args.csv_output:
            predictor.save_results_csv(results, args.csv_output)
        
        if args.json_output:
            predictor.save_results_json(results, args.json_output)
        
        # Show statistics
        if args.stats:
            stats = predictor.get_statistics(results)
            predictor.print_statistics(stats)
        
        return 0
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
