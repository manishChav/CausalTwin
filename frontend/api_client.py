
import requests

API_BASE_URL = "http://127.0.0.1:8000"


def get_api_status():
    try:
        response = requests.get(
            f"{API_BASE_URL}/",
            timeout=5
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        return {
            "status": "Disconnected",
            "error": str(error)
        }


def predict_failure(
    air_temp,
    process_temp,
    rot_speed,
    torque,
    tool_wear,
    machine_type
):
    params = {
        "air_temp": air_temp,
        "process_temp": process_temp,
        "rot_speed": rot_speed,
        "torque": torque,
        "tool_wear": tool_wear,
        "machine_type": machine_type
    }

    response = requests.get(
        f"{API_BASE_URL}/predict",
        params=params,
        timeout=10
    )

    response.raise_for_status()
    return response.json()


def what_if_simulation(baseline, modified):
    response = requests.post(
        f"{API_BASE_URL}/what-if",
        json={
            "baseline": baseline,
            "modified": modified
        },
        timeout=15
    )

    response.raise_for_status()
    return response.json()



def get_causal_discovery():
    response = requests.get(
        f"{API_BASE_URL}/discover",
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def get_causal_effect(control_value=40, treatment_value=50):
    params = {
        "control_value": control_value,
        "treatment_value": treatment_value
    }

    response = requests.get(
        f"{API_BASE_URL}/causal-effect",
        params=params,
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def get_all_causal_effects():
    response = requests.get(
        f"{API_BASE_URL}/causal-effects",
        timeout=60
    )

    response.raise_for_status()
    return response.json()


def get_combined_effect(control_values, treatment_values):
    response = requests.post(
        f"{API_BASE_URL}/combined-effect",
        json={
            "control_values": control_values,
            "treatment_values": treatment_values
        },
        timeout=60
    )

    response.raise_for_status()
    return response.json()

