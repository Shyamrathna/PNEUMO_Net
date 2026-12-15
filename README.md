# PNEUMO_Net: Automated Pneumonia Detection from Chest X-Ray Images Using a Convolutional Neural Network

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Keras-orange)
![Framework](https://img.shields.io/badge/Web-Flask%20%2F%20Django-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)
![Status](https://img.shields.io/badge/Status-Research%20Prototype-informational)

---

## Abstract

Pneumonia is an acute respiratory infection and a significant cause of morbidity and mortality worldwide, particularly among children and the elderly. Chest radiography is the most common diagnostic tool, but its interpretation depends on trained radiologists, who are often unavailable in rural and resource-constrained healthcare settings.

**PNEUMO_Net** is a deep learning-based screening system that uses a Convolutional Neural Network (CNN) to classify chest X-ray images as **Normal** or **Pneumonia**. The system reports a prediction confidence score and generates a structured PDF report, supporting faster and more consistent preliminary screening.

> **Disclaimer:** PNEUMO_Net is intended for academic and research purposes only. It is a decision-support tool and must not replace clinical diagnosis by a qualified medical professional.

---

## Table of Contents

1. [Objectives](#objectives)
2. [Key Features](#key-features)
3. [Dataset Description](#dataset-description)
4. [Methodology](#methodology)
5. [Model Architecture](#model-architecture)
6. [Technology Stack](#technology-stack)
7. [Project Structure](#project-structure)
8. [Getting Started: Steps to Run](#getting-started-steps-to-run)
9. [Model File Notice](#model-file-notice)
10. [Experimental Results](#experimental-results)
11. [Report Generation Module](#report-generation-module)
12. [Troubleshooting](#troubleshooting)
13. [Limitations](#limitations)
14. [Future Scope](#future-scope)
15. [Ethical Considerations](#ethical-considerations)
16. [Author](#author)
17. [License](#license)
18. [References](#references)

---

## Objectives

- Develop a CNN model that classifies chest X-rays as Normal or Pneumonia.
- Reduce dependence on manual radiograph interpretation for preliminary screening.
- Provide an accessible web interface for image upload and real-time prediction.
- Generate standardized PDF reports containing the prediction and confidence analysis.

## Key Features

- Binary classification of chest radiographs (Normal vs Pneumonia)
- Custom CNN trained with preprocessing, normalization and data augmentation
- Probability-based confidence score for every prediction
- Web interface for image upload and inference
- Automated PDF report with card-style layout and confidence visualization
- Modular design that integrates with Flask or Django back ends

## Dataset Description

| Attribute | Details |
|-----------|---------|
| Dataset | Chest X-Ray Images (Pneumonia) |
| Source | Kaggle (Kermany et al., Mendeley Data) |
| Image Type | Anterior-posterior chest radiographs (JPEG) |
| Classes | NORMAL, PNEUMONIA |

| Split | Normal | Pneumonia | Total |
|-------|--------|-----------|-------|
| Training | 1,341 | 3,875 | 5,216 |
| Validation | 8 | 8 | 16 |
| Testing | 234 | 390 | 624 |

The dataset is class-imbalanced. This was handled with data augmentation and class weighting during training.

> The dataset is **not included** in this repository. See [Getting Started](#getting-started-steps-to-run) for download instructions.

## Methodology

1. **Data Acquisition:** Chest X-ray images were obtained from a public repository.
2. **Preprocessing:** Images were resized to `150 × 150` pixels and normalized to the range [0, 1].
3. **Data Augmentation:** Random rotation, zoom, width/height shift and horizontal flip were applied to improve generalization.
4. **Model Training:** The CNN was trained with the Adam optimizer and binary cross-entropy loss.
5. **Evaluation:** Performance was assessed on the held-out test set using accuracy, precision, recall, specificity, F1-score, AUC and a confusion matrix.
6. **Deployment:** The trained model was integrated into a web application with PDF report generation.

## Model Architecture

```
Input Layer              (150 × 150 × 3)
Conv2D (32 filters, 3×3, ReLU) → MaxPooling2D
Conv2D (64 filters, 3×3, ReLU) → MaxPooling2D
Conv2D (128 filters, 3×3, ReLU) → MaxPooling2D
Conv2D (128 filters, 3×3, ReLU) → MaxPooling2D
Flatten
Dense (128, ReLU) → Dropout (0.5)
Dense (1, Sigmoid)       → Normal / Pneumonia
```

| Hyperparameter | Value |
|----------------|-------|
| Optimizer | Adam |
| Loss Function | Binary Cross-Entropy |
| Batch Size | [32] |
| Epochs | [XX] |
| Learning Rate | [0.001] |
| Callbacks | EarlyStopping, ReduceLROnPlateau, ModelCheckpoint |

## Technology Stack

| Category | Tools |
|----------|-------|
| Programming Language | Python 3.9+ |
| Deep Learning | TensorFlow, Keras |
| Image Processing | OpenCV, Pillow |
| Data Analysis | NumPy, Pandas |
| Visualization | Matplotlib, Seaborn |
| Evaluation | Scikit-learn |
| Web Framework | Flask / Django |
| Report Generation | ReportLab |

## Project Structure

```
PNEUMO_Net/
├── dataset/                      # NOT in repo: download separately
│   ├── train/
│   ├── val/
│   └── test/
├── models/
│   └── pneumonet_cnn.h5          # NOT in repo: see Model File Notice
├── notebooks/
│   └── pneumonia_cnn_training.ipynb
├── app/
│   ├── app.py
│   ├── report_generator.py
│   ├── templates/
│   └── static/
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Getting Started: Steps to Run

### Step 1: Prerequisites
- Python 3.9 or later
- pip and Git
- (Optional) A GPU with CUDA support for faster training

### Step 2: Clone the Repository
```bash
git clone https://github.com/<your-username>/PNEUMO_Net.git
cd PNEUMO_Net
```

### Step 3: Create a Virtual Environment
```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Get the Trained Model
The trained model file is not hosted on GitHub (see [Model File Notice](#model-file-notice)). Choose **one** of the options below.

**Option A: Download the pre-trained model (fastest)**

1. Download `pneumonet_cnn.h5` from: **[Add your Google Drive / Hugging Face / Kaggle link here]**
2. Place it inside the `models/` folder:
   ```
   PNEUMO_Net/models/pneumonet_cnn.h5
   ```

Or download it from the command line (Google Drive example):
```bash
pip install gdown
mkdir -p models
gdown "https://drive.google.com/uc?id=<YOUR_FILE_ID>" -O models/pneumonet_cnn.h5
```

**Option B: Train the model yourself**

1. Download the dataset from Kaggle: [Chest X-Ray Images (Pneumonia)](https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia)
2. Extract it so the folder layout matches:
   ```
   dataset/
   ├── train/  (NORMAL, PNEUMONIA)
   ├── val/    (NORMAL, PNEUMONIA)
   └── test/   (NORMAL, PNEUMONIA)
   ```
3. Open and run all cells of the training notebook:
   ```bash
   jupyter notebook notebooks/pneumonia_cnn_training.ipynb
   ```
4. The notebook saves the trained model to `models/pneumonet_cnn.h5`.

### Step 6: Run the Web Application
```bash
cd app
python app.py
```

### Step 7: Open in Browser
Go to **http://127.0.0.1:5000/**

### Step 8: Use the Application
1. Click **Upload** and select a chest X-ray image (JPG / JPEG / PNG).
2. Click **Predict**.
3. View the predicted class (Normal / Pneumonia) and the confidence score.
4. Click **Download Report** to save the PDF report.

### Optional: Run Inference from Python
```python
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import numpy as np

model = load_model("models/pneumonet_cnn.h5")

img = image.load_img("sample_xray.jpg", target_size=(150, 150))
x = np.expand_dims(image.img_to_array(img) / 255.0, axis=0)

probability = model.predict(x)[0][0]
label = "Pneumonia" if probability > 0.5 else "Normal"
print(f"Prediction: {label} (confidence: {max(probability, 1 - probability):.2%})")
```

---

## Model File Notice

The trained model (`pneumonet_cnn.h5`) exceeds GitHub's 100 MB per-file limit, so it is **not included** in this repository. You can obtain it in either of these ways:

- **Download** the pre-trained model from the external link in [Step 5, Option A](#step-5-get-the-trained-model).
- **Train it yourself** using the provided notebook ([Step 5, Option B](#step-5-get-the-trained-model)).

The `.gitignore` excludes the `models/` and `dataset/` folders so large files are never committed accidentally.

## Experimental Results

Evaluation was performed on the held-out test set (624 images).

| Metric | Value |
|--------|-------|
| Accuracy | 91.35 % |
| Precision | 89.62 % |
| Recall (Sensitivity) | 97.44 % |
| Specificity | 81.20 % |
| F1-Score | 93.37 % |
| AUC-ROC | 0.96 |

### Confusion Matrix

|                      | Predicted Normal | Predicted Pneumonia |
|----------------------|------------------|---------------------|
| **Actual Normal**    | 190 (TN)         | 44 (FP)             |
| **Actual Pneumonia** | 10 (FN)          | 380 (TP)            |

### Interpretation

The model shows high sensitivity (97.44%), so it detects most pneumonia cases and keeps false negatives low, which matters in a screening setting. Specificity is lower (81.20%), so some normal X-rays are flagged as pneumonia. This trade-off is acceptable for preliminary screening, since flagged cases would be reviewed by a clinician.

## Report Generation Module

For each prediction, the system generates a downloadable PDF report containing:

- Scan and patient information fields
- The uploaded chest X-ray image
- Classification result (Normal / Pneumonia)
- Dynamic confidence visualization
- Rounded card-style layout for readability
- A standard medical disclaimer

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `OSError: Unable to open file (models/pneumonet_cnn.h5)` | The model file is missing. Complete Step 5. |
| `ModuleNotFoundError` | Activate the virtual environment and run `pip install -r requirements.txt`. |
| TensorFlow version errors | Use Python 3.9 to 3.11 and the TensorFlow version listed in `requirements.txt`. |
| Wrong or low-confidence predictions | Use a frontal chest X-ray; the model expects images similar to the training data. |
| Port 5000 already in use | Change the port in `app.py`: `app.run(port=5001)`. |

## Limitations

- Trained on a single public dataset, so generalization to other hospitals, scanners and populations has not been validated.
- Performs binary classification only. It does not distinguish bacterial from viral pneumonia or detect other thoracic conditions.
- Not a clinically validated or regulatory-approved medical device.

## Future Scope

- Integrate Grad-CAM for visual explainability of model decisions
- Extend to multi-class classification (bacterial, viral, normal)
- Evaluate transfer learning models (VGG16, ResNet50, DenseNet, EfficientNet)
- Perform external validation on multi-center datasets
- Deploy as a cloud-hosted or mobile application

## Ethical Considerations

- Do not upload personally identifiable patient information without consent.
- Model outputs must be reviewed by a qualified clinician before any medical decision.
- Potential dataset bias should be assessed before any real-world use.
