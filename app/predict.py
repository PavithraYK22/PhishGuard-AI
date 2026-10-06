import os
import sys
import joblib
import pandas as pd

from flask import Flask, render_template, request


# ==========================================
# PROJECT PATHS
# ==========================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

SRC_PATH = os.path.join(PROJECT_ROOT, "src")

sys.path.insert(0, SRC_PATH)


# ==========================================
# IMPORT LIVE FEATURE EXTRACTOR
# ==========================================

from live_feature_extractor_v2 import get_live_features


# ==========================================
# LOAD MACHINE LEARNING MODEL
# ==========================================

MODEL_PATH = os.path.join(
    PROJECT_ROOT,
    "models",
    "phishguard_v2_random_forest.pkl"
)

model = joblib.load(MODEL_PATH)

print("PhishGuard-AI V2 model loaded successfully!")


# ==========================================
# FEATURES USED BY THE MODEL
# ==========================================

FEATURE_NAMES = [
    "URLLength",
    "DomainLength",
    "IsDomainIP",
    "NoOfSubDomain",
    "HasObfuscation",
    "NoOfObfuscatedChar",
    "ObfuscationRatio",
    "NoOfLettersInURL",
    "LetterRatioInURL",
    "NoOfDegitsInURL",
    "DegitRatioInURL",
    "NoOfEqualsInURL",
    "NoOfQMarkInURL",
    "NoOfAmpersandInURL",
    "NoOfOtherSpecialCharsInURL",
    "SpacialCharRatioInURL",
    "IsHTTPS",
    "HasFavicon",
    "NoOfURLRedirect",
    "NoOfSelfRedirect",
    "HasDescription",
    "NoOfPopup",
    "NoOfiFrame",
    "HasExternalFormSubmit",
    "HasSocialNet",
    "HasSubmitButton",
    "HasHiddenFields",
    "HasPasswordField",
    "Bank",
    "Pay",
    "Crypto",
    "HasCopyrightInfo"
]


# ==========================================
# PREDICTION FUNCTION
# ==========================================

def predict_website(url):

    features = get_live_features(url)

    if features is None:
        return {
            "result": "Unable to analyze",
            "phishing_probability": None,
            "legitimate_probability": None
        }

    feature_values = [
        features[name]
        for name in FEATURE_NAMES
    ]

    input_data = pd.DataFrame(
        [feature_values],
        columns=FEATURE_NAMES
    )

    prediction = model.predict(input_data)[0]

    probabilities = model.predict_proba(input_data)[0]

    class_probabilities = dict(
        zip(model.classes_, probabilities)
    )

    phishing_probability = class_probabilities.get(0, 0)

    legitimate_probability = class_probabilities.get(1, 0)

    if prediction == 0:
        result = "Phishing Website"
    else:
        result = "Legitimate Website"

    return {
        "result": result,
        "phishing_probability": phishing_probability,
        "legitimate_probability": legitimate_probability
    }


# ==========================================
# FLASK APPLICATION
# ==========================================

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    phishing_probability = None
    legitimate_probability = None

    if request.method == "POST":

        url = request.form.get("url", "").strip()

        if url:

            prediction = predict_website(url)

            result = prediction["result"]

            phishing_probability = prediction["phishing_probability"]

            legitimate_probability = prediction["legitimate_probability"]

    return render_template(
        "index.html",
        result=result,
        phishing_probability=phishing_probability,
        legitimate_probability=legitimate_probability
    )


# ==========================================
# START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )