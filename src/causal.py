
from pathlib import Path

import pandas as pd
import networkx as nx
import statsmodels.api as sm

from dowhy import CausalModel


# Load dataset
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


# Treatment defaults: control value, treatment value, unit
TREATMENT_DEFAULTS = {
    "Torque": (40, 50, "Nm"),
    "ToolWear": (100, 150, "min"),
    "RotSpeed": (1500, 1700, "rpm"),
    "AirTemp": (300, 301, "K"),
    "ProcessTemp": (310, 311, "K")
}

# Backdoor adjustment variables under the assumed DAG
ADJUSTMENT_SETS = {
    "Torque": ["AirTemp", "ProcessTemp", "RotSpeed", "ToolWear"],
    "ToolWear": [],
    "RotSpeed": [],
    "AirTemp": [],
    "ProcessTemp": []
}


def prepare_networkx_compatibility():
    if not hasattr(nx.algorithms, "d_separated"):
        nx.algorithms.d_separated = (
            nx.algorithms.d_separation.is_d_separator
        )


def estimate_single_treatment(
    treatment,
    control_value,
    treatment_value
):
    prepare_networkx_compatibility()

    if treatment not in TREATMENT_DEFAULTS:
        raise ValueError(f"Unsupported treatment: {treatment}")

    model = CausalModel(
        data=causal_data,
        treatment=treatment,
        outcome="MachineFailure",
        graph=causal_graph
    )

    estimand = model.identify_effect()

    estimate = model.estimate_effect(
        estimand,
        method_name="backdoor.linear_regression",
        control_value=control_value,
        treatment_value=treatment_value
    )

    # HC3 robust confidence interval
    adjustment_vars = ADJUSTMENT_SETS[treatment]
    regression_vars = [treatment] + adjustment_vars

    X = sm.add_constant(causal_data[regression_vars])

    ols = sm.OLS(
        causal_data["MachineFailure"],
        X
    ).fit(cov_type="HC3")

    delta = treatment_value - control_value

# Use the same HC3 regression for effect and confidence interval
    coefficient = float(ols.params[treatment])
    effect = coefficient * delta

    confidence_values = (
    ols.conf_int().loc[treatment].to_numpy(dtype=float) * delta
    )

    confidence_interval = sorted(confidence_values.tolist())

    unit = TREATMENT_DEFAULTS[treatment][2]

    return {
        "Treatment": treatment,
        "Outcome": "MachineFailure",
        "Control Value": control_value,
        "Treatment Value": treatment_value,
        "Unit": unit,
        "Estimated Effect (percentage points)": round(
            effect * 100, 2
        ),
        "95% Confidence Interval (percentage points)": [
        round(confidence_interval[0] * 100, 2),
        round(confidence_interval[1] * 100, 2)
        ]
    }


def estimate_causal_effect(
    control_value=40,
    treatment_value=50
):
    return estimate_single_treatment(
        "Torque",
        control_value,
        treatment_value
    )


def estimate_all_individual_effects():
    results = []

    for treatment, values in TREATMENT_DEFAULTS.items():
        control_value, treatment_value, _ = values

        result = estimate_single_treatment(
            treatment,
            control_value,
            treatment_value
        )

        results.append(result)

    return {
        "Analysis": "Individual Treatment Effects",
        "Outcome": "MachineFailure",
        "Results": results
    }


def estimate_combined_effect(control_values, treatment_values):
    """
    Estimate the joint effect of simultaneously changing
    two or more sensor variables.

    This is a conditional linear-regression estimate under
    the assumed causal model.
    """

    prepare_networkx_compatibility()

    valid_variables = list(TREATMENT_DEFAULTS.keys())

    if set(control_values) != set(treatment_values):
        raise ValueError(
            "Control and treatment variables must match."
        )

    if len(control_values) < 2:
        raise ValueError(
            "At least two variables are required."
        )

    for variable in control_values:
        if variable not in valid_variables:
            raise ValueError(
                f"Unsupported variable: {variable}"
            )

        if not (
            causal_data[variable].min()
            <= control_values[variable]
            <= causal_data[variable].max()
        ):
            raise ValueError(
                f"Control value for {variable} is outside "
                "the observed dataset range."
            )

        if not (
            causal_data[variable].min()
            <= treatment_values[variable]
            <= causal_data[variable].max()
        ):
            raise ValueError(
                f"Treatment value for {variable} is outside "
                "the observed dataset range."
            )

    # Fit a joint outcome regression using all five sensors
    variables = list(TREATMENT_DEFAULTS.keys())

    X = sm.add_constant(causal_data[variables])

    ols = sm.OLS(
        causal_data["MachineFailure"],
        X
    ).fit(cov_type="HC3")

    # Build the simultaneous intervention contrast
    contrast = pd.Series(
        0.0,
        index=ols.params.index
    )

    for variable in control_values:
        contrast[variable] = (
            treatment_values[variable]
            - control_values[variable]
        )

    effect = float(contrast @ ols.params)

    covariance = ols.cov_params()

    standard_error = float(
        (contrast @ covariance @ contrast) ** 0.5
    )

    lower = effect - 1.96 * standard_error
    upper = effect + 1.96 * standard_error

    return {
        "Analysis": "Combined Treatment Effect",
        "Outcome": "MachineFailure",
        "Changed Variables": list(control_values.keys()),
        "Control Values": control_values,
        "Treatment Values": treatment_values,
        "Estimated Joint Effect (percentage points)": round(
            effect * 100, 2
        ),
        "95% Confidence Interval (percentage points)": [
            round(lower * 100, 2),
            round(upper * 100, 2)
        ]
    }
