# AI-Based Military Intelligence & Threat Analysis Dashboard

A comprehensive, interactive data science dashboard designed to securely load, sanitize, and analyze the Global Terrorism Database (GTD). Built as an internship evaluation project, this tool provides rigorous spatial analysis, temporal trends, target profiling, and unsupervised machine learning capabilities.

## Features
- **Data Engineering Pipeline:** Automated validation, missing value imputation, and feature engineering (temporal scales, geospatial boundaries).
- **Interactive Visualizations:** 40+ Pre-aggregated Plotly WebGL charts spanning Trends, Geography, Casualties, and Weapons.
- **Machine Learning Integration:** Unsupervised K-Means clustering combined with PCA for dimension reduction and historical anomaly detection.
- **Statistical Rigor:** Spearman rank correlations and robust percentage derivations.
- **Responsive UI:** Dark/Light theme support, dynamic sidebar filtering, and graceful empty-state handling.

## Setup Instructions

1. **Clone the Repository:**
   ```bash
   git clone <your-repository-url>
   cd <repository-directory>
   ```

2. **Add Dataset:**
   Download the GTD dataset (CSV format) from the University of Maryland START program and place it in the root directory. *(Note: The dataset is excluded from version control via `.gitignore` due to its size).*

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Dashboard:**
   ```bash
   streamlit run app.py
   ```

## Project Methodology
* **Data Validation:** Initial extraction and integrity checks.
* **Data Cleaning:** Standardizes categorical text and strictly preserves historical `NaN` averages for unconfirmed casualties.
* **Statistical Analysis & ML:** Employs K-Means Clustering and PCA to group incident topologies.
* **Interactive Dashboard:** Feeds fully-sanitized data frames into Plotly natively.

## Author
**Ashwin Roger Baxla**  
Student at IIIT Naya Raipur.
