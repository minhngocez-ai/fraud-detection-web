from flask import Flask, render_template, request
import joblib
import pandas as pd
from pathlib import Path

app = Flask(__name__)
MODEL_PATH = Path("fraud_model.pkl")


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Mô hình chưa được huấn luyện. Chạy train_model.py trước khi khởi động web."
        )
    return joblib.load(MODEL_PATH)


model_info = load_model()
pipeline = model_info["pipeline"]
feature_columns = model_info["features"]


def format_risk(prob):
    if prob >= 0.75:
        return "HIGH"
    if prob >= 0.4:
        return "MEDIUM"
    return "LOW"


@app.route("/")
def home():
    return render_template("index.html", features=feature_columns)


@app.route("/predict", methods=["POST"])
def predict():
    inputs = {}
    for feature in feature_columns:
        value = request.form.get(feature)
        if value is None or value.strip() == "":
            return render_template(
                "index.html",
                features=feature_columns,
                error=f"Thiếu giá trị cho {feature}",
            )
        try:
            inputs[feature] = float(value)
        except ValueError:
            return render_template(
                "index.html",
                features=feature_columns,
                error=f"Giá trị không hợp lệ cho {feature}",
            )

    X = pd.DataFrame([inputs], columns=feature_columns).astype(float)
    probability = pipeline.predict_proba(X)[:, 1][0]
    prediction = int(probability >= 0.5)
    risk = format_risk(probability)

    result = {
        "predicted_fraud": prediction,
        "predicted_probability": probability,
        "risk_level": risk,
    }

    return render_template("index.html", features=feature_columns, result=result)


if __name__ == "__main__":
    app.run(debug=True)