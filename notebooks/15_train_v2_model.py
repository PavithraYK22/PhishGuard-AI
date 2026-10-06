import pandas as pd
import os
import sys
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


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
# FILE PATHS
# ============================================================

raw_file = os.path.join(
    project_root,
    "live_dataset",
    "phiusil_raw.csv"
)

output_file = os.path.join(
    project_root,
    "live_dataset",
    "v2_live_extracted_training_data.csv"
)

model_file = os.path.join(
    project_root,
    "models",
    "phishguard_v2_random_forest.pkl"
)


# ============================================================
# FEATURES USED BY MODEL
# ============================================================

feature_names = [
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


# ============================================================
# LOAD RAW PHIUSIIL DATASET
# ============================================================

print("\n========================================")
print("LOADING PHIUSIIL DATASET")
print("========================================")

df = pd.read_csv(raw_file)

print(
    "Original dataset shape:",
    df.shape
)


# ============================================================
# CHECK REQUIRED COLUMNS
# ============================================================

if "URL" not in df.columns:
    raise ValueError("URL column not found.")

if "label" not in df.columns:
    raise ValueError("label column not found.")


# ============================================================
# CREATE BALANCED SAMPLE
# ============================================================

phishing = df[df["label"] == 0]

legitimate = df[df["label"] == 1]


sample_size = 100


print("\n========================================")
print("CREATING BALANCED SAMPLE")
print("========================================")

print(
    "Phishing URLs available:",
    len(phishing)
)

print(
    "Legitimate URLs available:",
    len(legitimate)
)

print("\nUsing:")
print(
    "Phishing URLs  :",
    sample_size
)

print(
    "Legitimate URLs:",
    sample_size
)


phishing_sample = phishing.sample(
    n=sample_size,
    random_state=42
)

legitimate_sample = legitimate.sample(
    n=sample_size,
    random_state=42
)


sample_df = pd.concat(
    [
        phishing_sample,
        legitimate_sample
    ],
    ignore_index=True
)


sample_df = sample_df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)


# ============================================================
# EXTRACT FEATURES
# ============================================================

print("\n========================================")
print("LIVE FEATURE EXTRACTION")
print("========================================")

print(
    "Visiting 200 sampled URLs..."
)

print(
    "Unreachable websites will be skipped."
)


training_rows = []


for index, row in sample_df.iterrows():

    url = str(row["URL"])

    label = int(row["label"])


    print(
        f"\n[{index + 1}/{len(sample_df)}] "
        f"Processing: {url}"
    )


    try:

        # ----------------------------------------------------
        # OUR V2 EXTRACTOR
        # ----------------------------------------------------

        features = get_live_features(url)


        if features is None:

            print(
                "  -> Failed to extract features. Skipping."
            )

            continue


        # ----------------------------------------------------
        # IMPORTANT:
        # get_live_features() returns a DICTIONARY.
        #
        # Example:
        #
        # {
        #   "URLLength": 25,
        #   "DomainLength": 12,
        #   ...
        # }
        #
        # We directly retrieve values by feature name.
        # ----------------------------------------------------

        selected_features = {}


        for feature in feature_names:

            if feature not in features:

                raise ValueError(
                    f"Feature '{feature}' "
                    f"not found in extractor output."
                )


            selected_features[feature] = features[feature]


        # Add original PhiUSIIL label

        selected_features["label"] = label


        training_rows.append(
            selected_features
        )


        print(
            "  -> Successfully extracted."
        )


    except Exception as e:

        print(
            "  -> Error:",
            str(e)
        )

        continue


# ============================================================
# EXTRACTION COMPLETE
# ============================================================

print("\n========================================")
print("EXTRACTION COMPLETE")
print("========================================")


successful = len(training_rows)


print(
    "Successful samples:",
    successful
)


if successful < 100:

    raise ValueError(
        "Too few successful samples. "
        "At least 100 successful samples are required."
    )


# ============================================================
# CREATE DATAFRAME
# ============================================================

training_df = pd.DataFrame(
    training_rows
)


print(
    "\nTraining dataset shape:",
    training_df.shape
)


# ============================================================
# CLEAN NUMERIC FEATURES
# ============================================================

print("\n========================================")
print("CLEANING DATA")
print("========================================")


for feature in feature_names:

    training_df[feature] = pd.to_numeric(
        training_df[feature],
        errors="coerce"
    )


training_df["label"] = pd.to_numeric(
    training_df["label"],
    errors="coerce"
)


before_cleaning = len(training_df)


training_df = training_df.dropna(
    subset=feature_names + ["label"]
).reset_index(drop=True)


training_df["label"] = training_df[
    "label"
].astype(int)


after_cleaning = len(training_df)


print(
    "Rows before cleaning:",
    before_cleaning
)

print(
    "Rows after cleaning :",
    after_cleaning
)


# ============================================================
# LABEL DISTRIBUTION
# ============================================================

print("\n========================================")
print("LABEL DISTRIBUTION")
print("========================================")

print(
    training_df["label"].value_counts()
)


# ============================================================
# SAVE TRAINING DATA
# ============================================================

training_df.to_csv(
    output_file,
    index=False
)


print("\nTraining data saved to:")

print(
    output_file
)


# ============================================================
# PREPARE X AND Y
# ============================================================

X = training_df[
    feature_names
]

y = training_df[
    "label"
]


print("\n========================================")
print("DATA PREPARATION")
print("========================================")

print(
    "Feature shape:",
    X.shape
)

print(
    "Target shape:",
    y.shape
)


# ============================================================
# TRAIN / TEST SPLIT
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.20,

    random_state=42,

    stratify=y
)


print("\n========================================")
print("DATA SPLIT")
print("========================================")

print(
    "Training samples:",
    len(X_train)
)

print(
    "Testing samples :",
    len(X_test)
)


# ============================================================
# RANDOM FOREST
# ============================================================

print("\n========================================")
print("CREATING RANDOM FOREST")
print("========================================")


model = RandomForestClassifier(

    n_estimators=200,

    random_state=42,

    n_jobs=-1
)


# ============================================================
# TRAIN MODEL
# ============================================================

print("Training model...")


model.fit(
    X_train,
    y_train
)


print(
    "Training completed!"
)


# ============================================================
# PREDICTION
# ============================================================

y_pred = model.predict(
    X_test
)


# ============================================================
# METRICS
# ============================================================

accuracy = accuracy_score(
    y_test,
    y_pred
)

precision = precision_score(
    y_test,
    y_pred,
    zero_division=0
)

recall = recall_score(
    y_test,
    y_pred,
    zero_division=0
)

f1 = f1_score(
    y_test,
    y_pred,
    zero_division=0
)


# ============================================================
# RESULTS
# ============================================================

print("\n========================================")
print("V2 LIVE-EXTRACTED MODEL RESULTS")
print("========================================")

print(
    f"Accuracy  : {accuracy:.4f}"
)

print(
    f"Precision : {precision:.4f}"
)

print(
    f"Recall    : {recall:.4f}"
)

print(
    f"F1-Score  : {f1:.4f}"
)


# ============================================================
# CLASSIFICATION REPORT
# ============================================================

print("\n========================================")
print("CLASSIFICATION REPORT")
print("========================================")

print(
    classification_report(
        y_test,
        y_pred,

        target_names=[
            "Phishing",
            "Legitimate"
        ],

        zero_division=0
    )
)


# ============================================================
# CONFUSION MATRIX
# ============================================================

print("\n========================================")
print("CONFUSION MATRIX")
print("========================================")

print(
    confusion_matrix(
        y_test,
        y_pred
    )
)


# ============================================================
# FEATURE IMPORTANCE
# ============================================================

importance_df = pd.DataFrame({

    "Feature": feature_names,

    "Importance": model.feature_importances_

})


importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)


print("\n========================================")
print("TOP 15 FEATURE IMPORTANCE")
print("========================================")

print(
    importance_df.head(15).to_string(
        index=False
    )
)


# ============================================================
# SAVE MODEL
# ============================================================

print("\n========================================")
print("SAVING MODEL")
print("========================================")


joblib.dump(
    model,
    model_file
)


print(
    "Model saved to:"
)

print(
    model_file
)


# ============================================================
# COMPLETE
# ============================================================

print("\n========================================")
print("TRAINING COMPLETE")
print("========================================")

print(
    "The model was trained using features "
    "generated by our V2 live extractor."
)

print(
    "The same extractor can now be used "
    "for live URL prediction."
)