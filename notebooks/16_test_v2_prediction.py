import sys
import os
import joblib
import pandas as pd


# ============================================================
# PROJECT PATH
# ============================================================

project_root = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        ".."
    )
)

sys.path.append(project_root)


# ============================================================
# IMPORT V2 FEATURE EXTRACTOR
# ============================================================

from src.live_feature_extractor_v2 import get_live_features


# ============================================================
# LOAD V2 MODEL
# ============================================================

model_path = os.path.join(
    project_root,
    "models",
    "phishguard_v2_random_forest.pkl"
)

print("Loading V2 model...")

model = joblib.load(model_path)

print("Model loaded successfully!")


# ============================================================
# ENTER URL
# ============================================================

url = input(
    "\nEnter a URL to check: "
).strip()


# ============================================================
# EXTRACT URL + WEBPAGE FEATURES
# ============================================================

print("\nExtracting URL + webpage features...")

features = get_live_features(url)


if features is None:

    print("\nCould not extract features.")
    print("Please check the URL and try again.")

    sys.exit()


# ============================================================
# ALL 38 FEATURES FROM V2 EXTRACTOR
# ============================================================

all_feature_names = [
    # URL FEATURES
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

    # WEBPAGE FEATURES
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
    "HasCopyrightInfo",
    "NoOfImage",
    "NoOfCSS",
    "NoOfJS",
    "NoOfSelfRef",
    "NoOfEmptyRef",
    "NoOfExternalRef"
]


# ============================================================
# CREATE DATAFRAME WITH ALL FEATURES
# ============================================================

X_all = pd.DataFrame(
    [features],
    columns=all_feature_names
)


# ============================================================
# FEATURES USED BY THE TRAINED MODEL
# ============================================================

model_features = [
    # URL FEATURES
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

    # WEBPAGE SECURITY FEATURES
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


# ============================================================
# SELECT ONLY MODEL FEATURES
# ============================================================

X_live = X_all[model_features]


# ============================================================
# DISPLAY EXTRACTED FEATURES
# ============================================================

print("\n========================================")
print("FEATURES USED BY MODEL")
print("========================================")

for feature in model_features:

    print(
        f"{feature:30} : {X_live.iloc[0][feature]}"
    )


print("\nTotal features sent to model:", X_live.shape[1])


# ============================================================
# PREDICTION
# ============================================================

prediction = model.predict(
    X_live
)[0]


probabilities = model.predict_proba(
    X_live
)[0]


# ============================================================
# RESULT
# ============================================================

print("\n========================================")
print("PHISHGUARD-AI RESULT")
print("========================================")


if prediction == 0:

    print("RESULT     : 🚨 PHISHING")

else:

    print("RESULT     : ✅ LEGITIMATE")


# ============================================================
# PROBABILITIES
# ============================================================

phishing_probability = probabilities[0] * 100
legitimate_probability = probabilities[1] * 100


print(
    f"Phishing probability   : {phishing_probability:.2f}%"
)

print(
    f"Legitimate probability : {legitimate_probability:.2f}%"
)


print("\nPrediction completed!")