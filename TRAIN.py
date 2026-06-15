import os
import csv
import torch
import shutil
from pathlib import Path
from ultralytics import YOLO
from sklearn.model_selection import train_test_split
from datetime import datetime

# --- CONFIGURATION ---
SOURCE_GREY = r"C:\PY PROJECTS\SUGARCANE\dataset\annotated_grey_bg_images"
SOURCE_WHITE = r"C:\PY PROJECTS\SUGARCANE\dataset\annotated_white_bg_images"
FINAL_DATASET = r"C:\PY PROJECTS\SUGARCANE\processed_dataset"
YAML_PATH = r"C:\PY PROJECTS\SUGARCANE\sugarcane.yaml"
METRICS_CSV = r"C:\PY PROJECTS\SUGARCANE\training_metrics.csv"


def prepare_combined_dataset():
    """Merges grey and white folders then splits them into train/val/test."""
    all_images = []

    # Collect image-label pairs from both sources
    for source in [SOURCE_GREY, SOURCE_WHITE]:
        img_dir = Path(source) / "images"
        lbl_dir = Path(source) / "labels"

        if not img_dir.exists():
            print(f"Warning: {img_dir} does not exist. Skipping...")
            continue

        for img_name in os.listdir(img_dir):
            if img_name.lower().endswith(('.jpg', '.png', '.jpeg')):
                all_images.append({
                    'img_path': img_dir / img_name,
                    'lbl_path': lbl_dir / (img_name.rsplit('.', 1)[0] + ".txt"),
                    'name': img_name
                })

    if not all_images:
        raise ValueError("No images found in source directories!")

    # Split: 80% Train, 10% Val, 10% Test
    train_data, temp_data = train_test_split(all_images, test_size=0.2, random_state=42)
    val_data, test_data = train_test_split(temp_data, test_size=0.5, random_state=42)

    def move_to_split(data_list, split_name):
        img_dest = Path(FINAL_DATASET) / split_name / "images"
        lbl_dest = Path(FINAL_DATASET) / split_name / "labels"
        img_dest.mkdir(parents=True, exist_ok=True)
        lbl_dest.mkdir(parents=True, exist_ok=True)

        for item in data_list:
            # Copy image
            shutil.copy2(item['img_path'], img_dest / item['name'])
            # Copy label if exists
            if item['lbl_path'].exists():
                shutil.copy2(item['lbl_path'], lbl_dest / item['lbl_path'].name)

    move_to_split(train_data, 'train')
    move_to_split(val_data, 'val')
    move_to_split(test_data, 'test')

    print(f"\n{'=' * 60}")
    print(f"Dataset Prepared Successfully!")
    print(f"{'=' * 60}")
    print(f"Total Images: {len(all_images)}")
    print(f"Train: {len(train_data)} ({len(train_data) / len(all_images) * 100:.1f}%)")
    print(f"Val: {len(val_data)} ({len(val_data) / len(all_images) * 100:.1f}%)")
    print(f"Test: {len(test_data)} ({len(test_data) / len(all_images) * 100:.1f}%)")
    print(f"{'=' * 60}\n")


def extract_metrics_from_results(results_csv_path):
    """Extract metrics from YOLO's results.csv file."""
    metrics_data = []

    if not os.path.exists(results_csv_path):
        print(f"Warning: {results_csv_path} not found!")
        return metrics_data

    with open(results_csv_path, 'r') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames

        for row in reader:
            epoch_metrics = {
                'epoch': row.get('epoch', row.get('Epoch', 'N/A')),
                'train_box_loss': row.get('train/box_loss', 'N/A'),
                'train_cls_loss': row.get('train/cls_loss', 'N/A'),
                'train_dfl_loss': row.get('train/dfl_loss', 'N/A'),
                'val_box_loss': row.get('val/box_loss', 'N/A'),
                'val_cls_loss': row.get('val/cls_loss', 'N/A'),
                'val_dfl_loss': row.get('val/dfl_loss', 'N/A'),
                'precision': row.get('metrics/precision(B)', 'N/A'),
                'recall': row.get('metrics/recall(B)', 'N/A'),
                'mAP50': row.get('metrics/mAP50(B)', 'N/A'),
                'mAP50-95': row.get('metrics/mAP50-95(B)', 'N/A'),
            }
            metrics_data.append(epoch_metrics)

    return metrics_data


def save_enhanced_metrics(metrics_data, output_path):
    """Save metrics with calculated fields like F1, Accuracy, Error Rate."""

    with open(output_path, 'w', newline='') as f:
        fieldnames = [
            'Epoch', 'Precision', 'Recall', 'F1_Score', 'mAP50', 'mAP50-95',
            'Train_Box_Loss', 'Train_Cls_Loss', 'Train_DFL_Loss',
            'Val_Box_Loss', 'Val_Cls_Loss', 'Val_DFL_Loss', 'Error_Rate'
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for m in metrics_data:
            try:
                precision = float(m['precision']) if m['precision'] != 'N/A' else 0
                recall = float(m['recall']) if m['recall'] != 'N/A' else 0

                # Calculate F1 Score
                f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0

                # Error rate (1 - mAP50 as proxy)
                map50 = float(m['mAP50']) if m['mAP50'] != 'N/A' else 0
                error_rate = 1 - map50

                writer.writerow({
                    'Epoch': m['epoch'],
                    'Precision': f"{precision:.4f}",
                    'Recall': f"{recall:.4f}",
                    'F1_Score': f"{f1:.4f}",
                    'mAP50': f"{map50:.4f}",
                    'mAP50-95': m['mAP50-95'],
                    'Train_Box_Loss': m['train_box_loss'],
                    'Train_Cls_Loss': m['train_cls_loss'],
                    'Train_DFL_Loss': m['train_dfl_loss'],
                    'Val_Box_Loss': m['val_box_loss'],
                    'Val_Cls_Loss': m['val_cls_loss'],
                    'Val_DFL_Loss': m['val_dfl_loss'],
                    'Error_Rate': f"{error_rate:.4f}"
                })
            except (ValueError, TypeError) as e:
                print(f"Warning: Could not process metrics for epoch {m['epoch']}: {e}")
                continue


def train_on_cuda():
    """Main training function with enhanced monitoring."""

    # 1. Verify CUDA
    device = '0' if torch.cuda.is_available() else 'cpu'
    print(f"\n{'=' * 60}")
    print(f"TRAINING CONFIGURATION")
    print(f"{'=' * 60}")
    print(f"Device: {'GPU (CUDA)' if device == '0' else 'CPU'}")
    if device == '0':
        print(f"GPU Name: {torch.cuda.get_device_name(0)}")
        print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    print(f"{'=' * 60}\n")

    # 2. Prepare Data
    if not os.path.exists(FINAL_DATASET):
        print("Preparing dataset...")
        prepare_combined_dataset()
    else:
        print(f"Using existing dataset at: {FINAL_DATASET}\n")

    # Verify YAML exists
    if not os.path.exists(YAML_PATH):
        raise FileNotFoundError(f"YAML file not found: {YAML_PATH}")

    # 3. Load Model
    print("Loading YOLOv8 model...")
    model = YOLO("yolov8n.pt")

    # 4. Train with optimized parameters
    print("\nStarting training...\n")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_name = f'sugarcane_run_{timestamp}'

    results = model.train(
        data=YAML_PATH,
        epochs=100,
        imgsz=640,
        batch=16,
        device=device,
        name=run_name,

        # Optimization parameters
        patience=20,  # Early stopping patience
        save=True,  # Save checkpoints
        save_period=10,  # Save every 10 epochs

        # Data augmentation
        hsv_h=0.015,  # HSV-Hue augmentation
        hsv_s=0.7,  # HSV-Saturation
        hsv_v=0.4,  # HSV-Value
        degrees=10.0,  # Rotation
        translate=0.1,  # Translation
        scale=0.5,  # Scale
        shear=0.0,  # Shear
        perspective=0.0,  # Perspective
        flipud=0.0,  # Flip up-down
        fliplr=0.5,  # Flip left-right
        mosaic=1.0,  # Mosaic augmentation
        mixup=0.0,  # MixUp augmentation

        # Training parameters
        optimizer='auto',  # AdamW or SGD
        lr0=0.01,  # Initial learning rate
        lrf=0.01,  # Final learning rate
        momentum=0.937,  # Momentum
        weight_decay=0.0005,  # Weight decay
        warmup_epochs=3.0,  # Warmup epochs
        warmup_momentum=0.8,  # Warmup momentum
        warmup_bias_lr=0.1,  # Warmup bias learning rate

        # Validation and visualization
        plots=True,  # Generate plots
        val=True,  # Validate during training
        rect=False,  # Rectangular training
        cos_lr=False,  # Cosine learning rate scheduler
        close_mosaic=10,  # Disable mosaic last N epochs

        # Other
        seed=42,  # Random seed for reproducibility
        deterministic=True,  # Deterministic mode
        verbose=True  # Verbose output
    )

    # 5. Extract and save enhanced metrics
    print("\n" + "=" * 60)
    print("Extracting training metrics...")
    print("=" * 60)

    results_csv = Path(results.save_dir) / 'results.csv'
    metrics_data = extract_metrics_from_results(results_csv)

    if metrics_data:
        save_enhanced_metrics(metrics_data, METRICS_CSV)
        print(f"✓ Metrics saved to: {METRICS_CSV}")
    else:
        print("⚠ No metrics data found!")

    # 6. Final Evaluation
    print("\n" + "=" * 60)
    print("Running Final Evaluation on Test Set")
    print("=" * 60 + "\n")

    test_metrics = model.val(split='test', save_json=True, save_hybrid=True)

    print("\n" + "=" * 60)
    print("FINAL TEST RESULTS")
    print("=" * 60)
    print(f"Precision: {test_metrics.box.p:.4f}")
    print(f"Recall: {test_metrics.box.r:.4f}")
    print(f"mAP50: {test_metrics.box.map50:.4f}")
    print(f"mAP50-95: {test_metrics.box.map:.4f}")
    print("=" * 60)

    print(f"\nAll training artifacts saved to: {results.save_dir}")
    print(f"Best model weights: {results.save_dir}/weights/best.pt")

    return results


if __name__ == "__main__":
    try:
        results = train_on_cuda()
        print("\n✓ Training completed successfully!")
    except Exception as e:
        print(f"\n✗ Training failed with error: {str(e)}")
        raise