
from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel, Field, field_validator
from typing import Literal

from src.prediction import simulate_machine
from src.causal import (
    estimate_causal_effect,
    estimate_all_individual_effects,
    estimate_combined_effect
)
from src.discovery import discover_causal_graph


app = FastAPI(
    title="CausalTwin API",
    description="AI-powered Predictive Maintenance and What-if Simulation",
    version="1.1"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CausalTwin API",
        "status": "Running"
    }


@app.get("/predict")
def predict(
    air_temp: float = Query(ge=295.3, le=304.5),
    process_temp: float = Query(ge=305.7, le=313.8),
    rot_speed: float = Query(ge=1168, le=2886),
    torque: float = Query(ge=3.8, le=76.6),
    tool_wear: float = Query(ge=0, le=253),
    machine_type: Literal["L", "M", "H", "l", "m", "h"] = Query(...)
):
    return simulate_machine(
        air_temp,
        process_temp,
        rot_speed,
        torque,
        tool_wear,
        machine_type.upper()
    )


class MachineInput(BaseModel):
    air_temp: float = Field(ge=295.3, le=304.5)
    process_temp: float = Field(ge=305.7, le=313.8)
    rot_speed: float = Field(ge=1168, le=2886)
    torque: float = Field(ge=3.8, le=76.6)
    tool_wear: float = Field(ge=0, le=253)
    machine_type: Literal["L", "M", "H", "l", "m", "h"]

    @field_validator("machine_type")
    @classmethod
    def normalize_machine_type(cls, value):
        return value.upper()


@app.post("/what-if")
def what_if(baseline: MachineInput, modified: MachineInput):

    baseline_result = simulate_machine(**baseline.model_dump())
    modified_result = simulate_machine(**modified.model_dump())

    baseline_risk = baseline_result["Failure Probability (%)"]
    modified_risk = modified_result["Failure Probability (%)"]

    difference = round(modified_risk - baseline_risk, 2)

    return {
        "Baseline Failure Probability (%)": baseline_risk,
        "Modified Failure Probability (%)": modified_risk,
        "Change in Risk (percentage points)": difference
    }


@app.get("/causal-effect")
def causal_effect(
    control_value: float = Query(default=40, ge=3.8, le=76.6),
    treatment_value: float = Query(default=50, ge=3.8, le=76.6)
):
    return estimate_causal_effect(
        control_value=control_value,
        treatment_value=treatment_value
    )


@app.get("/causal-effects")
def all_causal_effects():
    return estimate_all_individual_effects()


class CombinedTreatmentInput(BaseModel):
    control_values: dict[str, float]
    treatment_values: dict[str, float]


@app.post("/combined-effect")
def combined_effect(data: CombinedTreatmentInput):

    try:
        return estimate_combined_effect(
            control_values=data.control_values,
            treatment_values=data.treatment_values
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.get("/discover")
def causal_discovery():
    return discover_causal_graph()
