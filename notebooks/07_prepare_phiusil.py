import pandas as pd
import os

# ==============================
# 1. LOAD RAW DATASET
# ==============================

input_file = os.path.join(
    os.path.dirname(__file__),
    "..",
    "live_dataset",
    "phiusil_raw.csv"
)

print("Loading PhiUSIIL dataset...")
df = pd.read_csv(input_file)

print("\nOriginal dataset shape:")
print(df.shape)


# ==============================
# 2. SELECT LIVE-USABLE FEATURES
# ==============================

selected_features = [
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
    "HasCopyrightInfo",
    "NoOfImage",
    "NoOfCSS",
    "NoOfJS",
    "NoOfSelfRef",
    "NoOfEmptyRef",
    "NoOfExternalRef"
]


# ==============================
# 3. CREATE CLEAN DATASET
# ==============================

clean_df = df[selected_features + ["label"]].copy()

print("\nSelected features:")
print(selected_features)

print("\nClean dataset shape:")
print(clean_df.shape)


# ==============================
# 4. CHECK MISSING VALUES
# ==============================

print("\nMissing values:")
print(clean_df.isnull().sum().sum())


# ==============================
# 5. CHECK DUPLICATES
# ==============================

duplicates = clean_df.duplicated().sum()

print("\nDuplicate rows:")
print(duplicates)


# ==============================
# 6. CHECK LABELS
# ==============================

print("\nLabel distribution:")
print(clean_df["label"].value_counts())


# ==============================
# 7. SAVE CLEAN DATASET
# ==============================

output_file = os.path.join(
    os.path.dirname(__file__),
    "..",
    "live_dataset",
    "phiusil_clean.csv"
)

clean_df.to_csv(output_file, index=False)

print("\n========================================")
print("PHIUSIIL CLEAN DATASET CREATED!")
print("========================================")

print("\nSaved to:")
print(output_file)

print("\nFinal shape:")
print(clean_df.shape)