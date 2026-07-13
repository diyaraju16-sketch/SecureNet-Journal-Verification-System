# Machine Learning Documentation – SecureNet Journal Verification

This document outlines the Machine Learning (ML) architecture, datasets, and algorithms used in the SecureNet platform to detect predatory and fake journals.

---

## 📂 Dataset Overview
SecureNet uses category-specific datasets to improve prediction accuracy across different academic fields.

### 📍 Dataset Location
All datasets are stored as CSV files in the following directory:
`c:\Users\aisha\Downloads\final projects\securenet\data\website_datasets\`

### 📊 Available Datasets
| Module | Dataset Filename | Description |
| :--- | :--- | :--- |
| **Technology** | `technology_websites.csv` | Focuses on engineering and IT related journals. |
| **Medical** | `medical_websites.csv` | Contains healthcare and biological science publications. |
| **Management** | `management_websites.csv` | Business, economics, and management journals. |
| **Arts & Humanities**| `art_humanities_websites.csv`| Social sciences and creative arts publications. |
| **Engineering** | `engineering_websites.csv` | Applied sciences and mechanical engineering journals. |
| **Other** | `other_websites.csv` | General purpose and multi-disciplinary journals. |

---

## 🔗 Connection & Integration
The ML engine is integrated into the Django framework to provide real-time scanning.

### 🛠️ How to Connect
The connection between the user interface and the ML logic follows this flow:
1. **Frontend**: User submits a URL via a module-specific form (e.g., `tech.html`).
2. **Django View**: The `ml_predict_view` in `predictions/views.py` receives the URL and selected category.
3. **ML Engine**: The view calls the `predict()` function in `predictions/ml_engine.py`.
4. **Model Loading**: The engine uses `load_models(module)` to fetch and train the specific dataset on-the-fly.

---

## 🧠 Machine Learning Implementation

### 1. Feature Extraction
Before prediction, the system extracts **10 numerical features** from the journal's URL:
- **URL Length**: Total character count.
- **Dots/Hyphens Count**: Numerical frequency of separators.
- **Digit Ratio**: Percentage of numbers in the URL.
- **HTTPS Presence**: Security protocol verification.
- **Token Hits**: Detection of suspicious words (e.g., "fast", "payment", "approval").
- **TLD Risk**: High-risk top-level domains (e.g., `.xyz`, `.top`, `.click`).

### 2. Algorithms Used
SecureNet utilizes a **Hybrid Ensemble Approach** combining three distinct algorithms:

*   **Decision Tree Classifier**:
    *   **Config**: `max_depth=5`
    *   **Role**: Handles non-linear relationships between URL features.
*   **Random Forest Classifier**:
    *   **Config**: `n_estimators=120`, `max_depth=7`
    *   **Role**: Reduces variance and improves generalization by building multiple trees.
*   **K-Means Clustering**:
    *   **Config**: `n_clusters=2`
    *   **Role**: Unsupervised grouping to identify natural patterns of "risky" behavior.

### 3. Prediction Logic
Instead of relying on a single model, SecureNet averages the output of all three models:
`Final Risk Score = (Decision Tree Score + Random Forest Score + Cluster Risk) / 3`

### 4. Classification Verdicts
| Risk Score | Verdict | UI Indicator |
| :--- | :--- | :--- |
| **0% - 35%** | **Original** | Verified ✅ |
| **36% - 65%** | **Suspicious** | Warning ⚠️ |
| **66% - 100%** | **Fake** | Dangerous 🚨 |

---

## 🚀 Performance Optimization
The system uses `lru_cache` to keep the 8 most recently used model bundles in memory, ensuring subsequent scans for the same category are near-instantaneous.
