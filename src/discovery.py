
from pathlib import Path

import pandas as pd
from causallearn.search.ConstraintBased.PC import pc


BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "dataset" / "causal_discovery_dataset.csv"


def discover_causal_graph():

    df = pd.read_csv(DATASET_PATH)

    columns = [
        "Air temperature [K]",
        "Process temperature [K]",
        "Rotational speed [rpm]",
        "Torque [Nm]",
        "Tool wear [min]"
    ]

    data = df[columns].copy()

    feature_names = [
        "AirTemp",
        "ProcessTemp",
        "RotSpeed",
        "Torque",
        "ToolWear"
    ]

    cg = pc(
        data.values,
        alpha=0.05,
        indep_test="fisherz"
    )

    graph = cg.G
    edges = []

    for i in range(len(feature_names)):
        for j in range(i + 1, len(feature_names)):

            first = graph.graph[i, j]
            second = graph.graph[j, i]

            if first == 0 and second == 0:
                continue

            if first == -1 and second == -1:
                relationship = "Undirected"

            elif first == 1 and second == -1:
                relationship = "Directed"
            
            elif first == -1 and second == 1:
                relationship = "Directed"

            else:
                relationship = "Partially Directed / Uncertain"

            edges.append({
                "Source": feature_names[i],
                "Target": feature_names[j],
                "Relationship": relationship,
                "Endpoint at Source": int(second),
                "Endpoint at Target": int(first)
            })

    return {
        "Algorithm": "PC Algorithm",
        "Significance Level": 0.05,
        "Variables": feature_names,
        "Discovered Relationships": edges
    }
