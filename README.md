<div align="center">

# 🌿 SUGARCANE

### YOLOv8 Real-Time Bud & Node Detection for Automated Industrial Cutter

<p>
<img src="https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/YOLOv8-00FFFF?style=flat&logo=yolo&logoColor=black"/>
<img src="https://img.shields.io/badge/PyTorch-EE4C2C?style=flat&logo=pytorch&logoColor=white"/>
<img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=flat&logo=opencv&logoColor=white"/>
<img src="https://img.shields.io/badge/PyQt5-41CD52?style=flat&logo=qt&logoColor=white"/>
</p>

An applied computer vision and industrial automation system using YOLOv8<br/>for real-time sugarcane bud and strip detection on automated cutting machinery.

</div>

---

## Overview

**SUGARCANE** is a computer vision and industrial automation project designed for automated sugarcane bud cutting machinery. In precision agriculture and seed preparation, identifying bud and node locations with high spatial accuracy is critical for automated pneumatic or mechanical cutting.

This repository provides an end-to-end pipeline:
1. **Multi-Condition Dataset Pipeline** — Ingesting, labeling, and standardizing sugarcane imagery across varied lighting (white vs. grey backgrounds) into train/val/test splits.
2. **YOLOv8 Detection Model** — CUDA-accelerated training targeting `bud` and `strip` classes with extensive data augmentation (mosaic, HSV jitter, affine transforms).
3. **Industrial Control UI** — A full-featured PyQt5 control interface (`Sugarcane Bud Cutter - Professional Control System`) featuring real-time video feeds, motor & rotation speed regulators, AI confidence thresholds, and pneumatic cutter delay controls.

## Pipeline Architecture

```
┌─────────────────────────┐     ┌────────────────────────┐
│  Multi-Source Dataset   │────▶│      STRUCTURE.py      │
│ (Grey & White BGs)     │     │  Dataset Consolidation │
└─────────────────────────┘     └───────────┬────────────┘
                                            │
                                            ▼
┌─────────────────────────┐     ┌────────────────────────┐
│ Industrial Control UI   │◀────│    YOLOv8 Training     │
│  (PyQt5 - UI3.py)       │     │ (TRAIN.py / CUDA opt)  │
│  • Live camera feed     │     └────────────────────────┘
│  • Bud / strip tracking │
│  • Cutter delay control │
└─────────────────────────┘
```

## Features

- **YOLOv8 Bud & Strip Detection** — Real-time object detection fine-tuned on custom annotated sugarcane images (`names: {0: 'bud', 1: 'strip'}`).
- **CUDA-Accelerated Training Pipeline** — Automated dataset splitting (80/10/10), validation curves, and metric extraction (`Precision`, `Recall`, `F1-Score`, `mAP50`, `mAP50-95`) saved to structured CSV logs.
- **Industrial Machine Control UI (`UI3.py`)** — Desktop control application with live diagnostic dashboards, motor speed regulation, rotation controls, and pneumatic cutter timing triggers.
- **Robust Augmentation Suite** — Mosaic augmentation, HSV hue/saturation jitter, scaling, and affine transformations for varying agricultural environments.
- **Multiple UI Iterations** — Progressive interface improvements from diagnostic test rigs (`UI.py`, `UI2.py`) to the production machine control station (`UI3.py`).

## Tech Stack

| Component | Technology |
|:---|:---|
| **Language** | Python |
| **Object Detection** | Ultralytics YOLOv8 (`yolov8n.pt`) |
| **Deep Learning** | PyTorch (CUDA GPU acceleration) |
| **Vision & Processing** | OpenCV, NumPy, Scikit-learn |
| **Control System UI** | PyQt5 / PyQt6 |
| **Configuration** | `sugarcane.yaml` |

## Project Structure

```
SUGARCANE/
├── TRAIN.py              # CUDA training script with automated metrics logging
├── STRUCTURE.py           # Dataset preprocessing, augmentation & organization
├── CONVERTUI.py           # Annotation conversion utilities
├── UI.py                  # Industrial System Control UI (v1)
├── UI2.py                 # Diagnostic Control UI (v2)
├── UI3.py                 # Sugarcane Bud Cutter - Professional Control Station (v3)
├── sugarcane.yaml         # YOLO dataset configuration (classes: bud, strip)
├── test.py                # Model validation and test script
├── processed_dataset/     # Prepared train/val/test splits
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.8+
- NVIDIA GPU with CUDA support (recommended for training and real-time inference)

### Installation

```bash
# Clone the repository
git clone https://github.com/rafay-byte/SUGARCANE.git
cd SUGARCANE

# Install dependencies
pip install ultralytics torch opencv-python PyQt5 scikit-learn
```

### Usage

```bash
# 1. Prepare and split dataset
python STRUCTURE.py

# 2. Train the YOLOv8 model on GPU
python TRAIN.py

# 3. Launch the industrial cutter control interface
python UI3.py
```

## Contributing

Contributions, issues, and feature requests are welcome. Feel free to check the issues page or submit a pull request.

## License

This project is provided as-is for educational, agricultural research, and industrial automation development purposes.

---

<div align="center">
<sub>Developed by <a href="https://github.com/rafay-byte">Abdul Rafay Khalid</a> • BS AI Student @ PAF-IAST</sub>
</div>
