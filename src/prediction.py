
from pathlib import Path

import joblib
import pandas as pd


# Locate and load the trained model
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"

model = joblib.load(MODEL_DIR / "xgboost.pkl")
feature_names = joblib.load(MODEL_DIR / "feature_names.pkl")


def predict_failure(input_data):
    input_data = input_data[feature_names]
    probability = model.predict_proba(input_data)[0][1]

    return round(float(probability) * 100, 2)


def simulate_machine(
    air_temp,
    process_temp,
    rot_speed,
    torque,
    tool_wear,
    machine_type
):

    if machine_type not in ["L", "M", "H"]:
        raise ValueError("Machine type must be L, M, or H")

    if not 295.3 <= air_temp <= 304.5:
        raise ValueError("Air temperature must be between 295.3 and 304.5 K")

    if not 305.7 <= process_temp <= 313.8:
        raise ValueError("Process temperature must be between 305.7 and 313.8 K")

    if not 1168 <= rot_speed <= 2886:
        raise ValueError("Rotational speed must be between 1168 and 2886 RPM")

    if not 3.8 <= torque <= 76.6:
        raise ValueError("Torque must be between 3.8 and 76.6 Nm")

    if not 0 <= tool_wear <= 253:
        raise ValueError("Tool wear must be between 0 and 253 minutes")

    machine = pd.DataFrame([{
        "Air temperature K": air_temp,
        "Process temperature K": process_temp,
        "Rotational speed rpm": rot_speed,
        "Torque Nm": torque,
        "Tool wear min": tool_wear,
        "Type_L": 1 if machine_type == "L" else 0,
        "Type_M": 1 if machine_type == "M" else 0
    }])

    probability = predict_failure(machine)

    return {
        "Machine Type": machine_type,
        "Failure Probability (%)": probability
    }
