import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import confusion_matrix

def train_model():

    raw = pd.read_csv("nsl_kdd.csv", header=None)

    # FIX CSV QUOTE ISSUE
    if raw.shape[1] == 1:
        raw = raw[0].str.replace('"', '', regex=False)
        data = raw.str.split(",", expand=True)
    else:
        data = raw

    data = data.dropna()

    X = data.iloc[:, :-1]
    y = data.iloc[:, -1]

    # Encode categorical columns
    for col in X.columns:
        if X[col].dtype == object:
            X[col] = LabelEncoder().fit_transform(X[col].astype(str))

    y = LabelEncoder().fit_transform(y.astype(str))

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestClassifier(n_estimators=50)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    accuracy = model.score(X_test, y_test)
    cm = confusion_matrix(y_test, y_pred)

    return model, accuracy, cm