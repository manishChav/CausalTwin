
from pathlib import Path

import pandas as pd
import networkx as nx
import statsmodels.api as sm

from dowhy import CausalModel



# Locate and load dataset
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "dataset" / "causal_discovery_dataset.csv"

df = pd.read_csv(DATASET_PATH)

causal_data = df[
    [
        "Air temperature [K]",
        "Process temperature [K]",
        "Rotational speed [rpm]",
        "Torque [Nm]",
        "Tool wear [min]",
        "Machine failure"
    ]
].copy()

causal_data = causal_data.rename(columns={
    "Air temperature [K]": "AirTemp",
    "Process temperature [K]": "ProcessTemp",
    "Rotational speed [rpm]": "RotSpeed",
    "Torque [Nm]": "Torque",
    "Tool wear [min]": "ToolWear",
    "Machine failure": "MachineFailure"
})


# Assumed causal graph from the existing DoWhy notebook
causal_graph = """
digraph {
    AirTemp -> Torque;
    AirTemp -> MachineFailure;
    ProcessTemp -> Torque;
    ProcessTemp -> MachineFailure;
    RotSpeed -> Torque;
    RotSpeed -> MachineFailure;
    ToolWear -> Torque;
    ToolWear -> MachineFailure;
    Torque -> MachineFailure;
}
"""


def estimate_causal_effect(control_value=40, treatment_value=50):

    # Compatibility workaround for NetworkX
    if not hasattr(nx.algorithms, "d_separated"):
        nx.algorithms.d_separated = (
            nx.algorithms.d_separation.is_d_separator
        )

    model = CausalModel(
        data=causal_data,
        treatment="Torque",
        outcome="MachineFailure",
        graph=causal_graph
    )

    identified_estimand = model.identify_effect()

    estimate = model.estimate_effect(
        identified_estimand,
        method_name="backdoor.linear_regression",
        control_value=control_value,
        treatment_value=treatment_value
    )

    # HC3 robust confidence interval
    X = causal_data[
        ["Torque", "RotSpeed", "ProcessTemp", "ToolWear", "AirTemp"]
    ]

    X = sm.add_constant(X)

    ols = sm.OLS(
        causal_data["MachineFailure"],
        X
    ).fit(cov_type="HC3")

    effect = float(estimate.value)

    confidence_interval = (
        ols.conf_int().loc["Torque"] *
        (treatment_value - control_value)
    )

    return {
        "Treatment": "Torque",
        "Outcome": "MachineFailure",
        "Control Value (Nm)": control_value,
        "Treatment Value (Nm)": treatment_value,
        "Estimated Effect (percentage points)": round(effect * 100, 2),
        "95% Confidence Interval (percentage points)": [
            round(float(confidence_interval.iloc[0]) * 100, 2),
            round(float(confidence_interval.iloc[1]) * 100, 2)
        ]
    }

