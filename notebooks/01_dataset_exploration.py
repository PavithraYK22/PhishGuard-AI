import pandas as pd

data_path = r"C:\Users\Pavithra YK\Desktop\PhishGuard-AI\dataset\Training Dataset.arff"

df = pd.read_csv(data_path, comment="@", header=None)

columns = [
    "having_ip_address",
    "url_length",
    "shortining_service",
    "having_at_symbol",
    "double_slash_redirecting",
    "prefix_suffix",
    "having_sub_domain",
    "sslfinal_state",
    "domain_registration_length",
    "favicon",
    "port",
    "https_token",
    "request_url",
    "url_of_anchor",
    "links_in_tags",
    "sfh",
    "submitting_to_email",
    "abnormal_url",
    "redirect",
    "on_mouseover",
    "rightclick",
    "popupwindow",
    "iframe",
    "age_of_domain",
    "dnsrecord",
    "web_traffic",
    "page_rank",
    "google_index",
    "links_pointing_to_page",
    "statistical_report",
    "result"
]

df.columns = columns

print(df.head())
print("\nShape:", df.shape)
print("\nColumn names:")
print(df.columns.tolist())
print("\nResult distribution:")
print(df["result"].value_counts())
print("\nMissing values:")
print(df.isnull().sum().sum())
X = df.drop("result", axis=1)
y = df["result"]

print("\nFeatures shape:", X.shape)
print("Target shape:", y.shape)
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nTraining data:", X_train.shape)
print("Testing data:", X_test.shape)

from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

print("\nModel training completed!")

from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print("\nAccuracy:", accuracy)
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

import pandas as pd

feature_importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": model.feature_importances_
})

feature_importance = feature_importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nFeature Importance:")
print(feature_importance)

import shap

# Create SHAP explainer for our Random Forest
explainer = shap.TreeExplainer(model)

# Explain a small sample from the test data
X_sample = X_test.iloc[:100]

shap_values = explainer.shap_values(X_sample)

print("\nSHAP analysis completed!")
print("SHAP array shape:", shap_values.shape)
# SHAP Summary Plot
shap.summary_plot(
    shap_values[:, :, 1],
    X_sample
)


import joblib

model_path = r"C:\Users\Pavithra YK\Desktop\PhishGuard-AI\models\phishguard_random_forest.pkl"

joblib.dump(model, model_path)

print("\nModel saved successfully!")

from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

# Scale the features for Logistic Regression
scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Create Logistic Regression model
lr_model = LogisticRegression(
    max_iter=1000,
    random_state=42
)

# Train the model
lr_model.fit(X_train_scaled, y_train)

# Make predictions
lr_pred = lr_model.predict(X_test_scaled)

# Calculate accuracy
lr_accuracy = accuracy_score(y_test, lr_pred)

print("\nLogistic Regression Accuracy:", lr_accuracy)

from sklearn.svm import SVC

# Create SVM model
svm_model = SVC(
    kernel="rbf",
    random_state=42,
    cache_size=2000
)

# Train the model
svm_model.fit(X_train_scaled, y_train)

# Make predictions
svm_pred = svm_model.predict(X_test_scaled)

# Calculate accuracy
svm_accuracy = accuracy_score(y_test, svm_pred)

print("\nSVM Accuracy:", svm_accuracy)

print("\n========== FEATURE VALUES ==========")

for column in X.columns:
    print(column, ":", sorted(X[column].unique()))