# 🛡️ PhishGuard-AI

## AI-Powered Phishing Website Detection

PhishGuard-AI is a machine-learning-based web application that analyzes a website URL and its webpage characteristics to predict whether the website is **Phishing** or **Legitimate**.

The system extracts security-related features from both the URL and the webpage, then uses a **Random Forest classifier** to generate the final prediction along with phishing and legitimate probabilities.

### 🔄 How It Works

**User enters URL**
↓
**URL & Webpage Feature Extraction**
↓
**Random Forest Machine Learning Model**
↓
**Phishing / Legitimate Prediction**
↓
**Probability Displayed on Web Interface**

### 🎯 Project Goal

The goal of PhishGuard-AI is to provide a simple tool that can help users identify potentially suspicious websites before interacting with them.


## 🔍 Features

### 1. URL Analysis

The system analyzes different characteristics of the entered URL, including:

* URL length
* Domain length
* Number of subdomains
* Digits and special characters
* URL obfuscation
* HTTPS usage

### 2. Webpage Analysis

PhishGuard-AI also analyzes the actual webpage for security-related indicators such as:

* Favicon
* Redirects
* Forms
* Hidden fields
* Password fields
* Social-network links
* Payment-related keywords
* Banking-related keywords
* Cryptocurrency-related keywords
* Copyright information

### 3. Machine Learning Prediction

The extracted features are provided to a **Random Forest classifier**, which predicts whether the website is:

* 🚨 **Phishing Website**
* ✅ **Legitimate Website**

The application also displays the predicted probability for both classes.


## 📊 Dataset

PhishGuard-AI uses the **PhiUSIIL phishing and legitimate website dataset** for model development.

The dataset contains website-related URL and webpage features with labeled examples of:

* Phishing websites
* Legitimate websites

A balanced subset of live URLs was used to extract features using the same feature-extraction pipeline used by the application.

## 🤖 Machine Learning Model

The project uses a **Random Forest Classifier** for phishing website detection.

### Model Configuration

* Algorithm: Random Forest
* Number of trees: 200
* Training samples: 200
* Phishing samples: 100
* Legitimate samples: 100
* Test samples: 40
* Features used: 32

### Model Performance

| Metric    | Score |
| --------- | ----: |
| Accuracy  |   95% |
| Precision |   95% |
| Recall    |   95% |
| F1-Score  |   95% |

> **Note:** The reported 95% score is based on a small held-out test set of 40 samples and should not be interpreted as real-world accuracy.

## 🛠️ Technology Stack

### Programming Language

* Python

### Machine Learning

* Scikit-learn
* Random Forest Classifier
* Pandas
* NumPy

### Web Development

* Flask
* HTML
* CSS
* JavaScript

### Webpage Analysis

* Requests
* BeautifulSoup

### Model & Data Tools

* Joblib
* UCI Machine Learning Repository datasets

### Development Environment

* Visual Studio Code
* Python Virtual Environment (venv)
* Git / GitHub


## 📁 Project Structure

```text
PhishGuard-AI/
│
├── app/
│   ├── predict.py
│   └── templates/
│       └── index.html
│
├── dataset/
│   └── Training Dataset.arff
│
├── live_dataset/
│   ├── live_urls.csv
│   ├── live_features.csv
│   ├── live_training_data.csv
│   └── phiusil_raw.csv
│
├── models/
│   └── phishguard_v2_random_forest.pkl
│
├── notebooks/
│   ├── 01_dataset_exploration.py
│   ├── 02_svm_test.py
│   ├── 03_shap_explainability.py
│   └── 15_train_v2_model.py
│
├── src/
│   └── live_feature_extractor_v2.py
│
├── venv/
│
└── README.md
```


## 📈 Results

The trained Random Forest model was evaluated on a held-out test set.

### Model Evaluation

* **Accuracy:** 95%
* **Precision:** 95%
* **Recall:** 95%
* **F1-Score:** 95%

The model achieved **19 correct predictions out of 20** for each class in the test set, resulting in the following confusion matrix:

```text
                 Predicted
              Phishing  Legitimate

Actual Phishing     19        1
Actual Legitimate    1       19
```

### Live Application Testing

The Flask application was also tested using several legitimate and synthetic suspicious URLs.

| Test Website             | Prediction   |
| ------------------------ | ------------ |
| Google                   | ✅ Legitimate |
| Microsoft                | ✅ Legitimate |
| Wikipedia                | ✅ Legitimate |
| Amazon                   | ✅ Legitimate |
| Synthetic suspicious URL | 🚨 Phishing  |

The live tests demonstrate that the application can extract features from an entered URL, process them through the trained model, and display a phishing or legitimate prediction with probabilities.

## ⚠️ Limitations

* The current model was trained and evaluated using a relatively small live-extracted sample.
* Website content can change over time, which may affect predictions.
* A legitimate website may occasionally be classified as suspicious, or vice versa.
* Live webpage analysis depends on the availability and accessibility of the website.
* The model should be considered a decision-support tool rather than a guarantee of website safety.

## 🚀 Future Improvements

* Train the model using a larger and more diverse live dataset.
* Add more advanced URL and webpage security features.
* Improve detection of newly created phishing websites.
* Add real-time threat intelligence and domain reputation checks.
* Improve the user interface and provide detailed explanations for predictions.
* Deploy PhishGuard-AI as a cloud-based web application.
* Explore advanced machine-learning and deep-learning approaches for improved detection.


## ▶️ How to Run

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
cd PhishGuard-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Flask Application

```bash
python app\predict.py
```

### 6. Open the Web Application

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

Enter a website URL and click **Check URL** to receive the prediction.

## References

1. Prasad, A., & Chandra, S. (2024). PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning. Computers & Security, 136, 103545.  
   https://doi.org/10.1016/j.cose.2023.103545

2. Aljofey, A., Jiang, Q., Rasool, A., et al. (2022). An effective detection approach for phishing websites using URL and HTML features. Scientific Reports, 12, 8842.  
   https://doi.org/10.1038/s41598-022-10841-5

3. Sahingoz, O. K., Buber, E., Demir, O., & Diri, B. (2019). Machine learning based phishing detection from URLs. Expert Systems with Applications, 117, 345–357.  
   https://doi.org/10.1016/j.eswa.2018.09.029

4. Lundberg, S. M., & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. Advances in Neural Information Processing Systems 30.  
   https://arxiv.org/abs/1705.07874

5. Kehkashan, T., Abdelhaq, M., Al-Shamayleh, A. S., et al. (2025). Explainable phishing website detection for secure and sustainable cyber infrastructure. Scientific Reports, 15, 41751.  
   https://doi.org/10.1038/s41598-025-27984-w

6. UCI Machine Learning Repository. PhiUSIIL Phishing URL (Website) Dataset.  
   https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset
