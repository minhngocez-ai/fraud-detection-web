# Fraud Detection Flask App

This is a simple Flask web application for predicting fraud risk from transaction features.

## Files

- `app.py`: Flask application entry point.
- `templates/index.html`: HTML template for the input form and prediction result.
- `train_model.py`: training script for building the fraud model.
- `fraud_model.pkl`: trained model used by the app.
- `fraud_tests_export_20260501_080333.csv`: sample CSV export data.

## Setup

1. Create a Python virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

2. Install dependencies:

```powershell
pip install flask pandas joblib
```

3. Run the Flask app:

```powershell
python app.py
```

4. Open the browser at:

```
http://127.0.0.1:5000
```

## Notes

- The app expects a trained model file at `fraud_model.pkl`.
- If you need to retrain the model, use `train_model.py`.
- The web UI currently accepts manual feature inputs and returns a fraud prediction.

## Push to GitHub

A helper script is included to push the current folder to GitHub via the REST API.

1. Create a GitHub personal access token with `repo` scope.
2. Set it in the environment:

```powershell
$env:GITHUB_TOKEN = "<your-token>"
```

3. Run:

```powershell
python push_to_github.py --owner <your-username> --repo <repo-name>
```

If the repository does not exist, the script will create it for your authenticated user.
