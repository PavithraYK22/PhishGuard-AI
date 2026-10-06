import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score


# Load dataset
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


# Separate features and target
X = df.drop("result", axis=1)
y = df["result"]


# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# Scale data for Logistic Regression and SVM
scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)


# ---------------- RANDOM FOREST ----------------

rf_model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

rf_model.fit(X_train, y_train)

rf_pred = rf_model.predict(X_test)


# ---------------- LOGISTIC REGRESSION ----------------

lr_model = LogisticRegression(
    max_iter=1000,
    random_state=42
)

lr_model.fit(X_train_scaled, y_train)

lr_pred = lr_model.predict(X_test_scaled)


# ---------------- SVM ----------------

svm_model = SVC(
    kernel="rbf",
    random_state=42,
    cache_size=2000
)

svm_model.fit(X_train_scaled, y_train)

svm_pred = svm_model.predict(X_test_scaled)


# ---------------- MODEL COMPARISON ----------------

models = {
    "Random Forest": (y_test, rf_pred),
    "Logistic Regression": (y_test, lr_pred),
    "SVM": (y_test, svm_pred)
}

results = []

for model_name, (actual, predicted) in models.items():

    results.append({
        "Model": model_name,
        "Accuracy": accuracy_score(actual, predicted),
        "Precision": precision_score(actual, predicted, pos_label=-1),
        "Recall": recall_score(actual, predicted, pos_label=-1),
        "F1-Score": f1_score(actual, predicted, pos_label=-1)
    })


results_df = pd.DataFrame(results)

print("\n========== MODEL COMPARISON ==========")
print(results_df.to_string(index=False))