
import streamlit as st
from api_client import (
    get_api_status,
    get_all_causal_effects,
    get_combined_effect
)

st.set_page_config(
    page_title="CausalTwin | Predictive Maintenance",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 CausalTwin")
st.subheader("AI-Powered Predictive Maintenance & Causal Analysis")

st.divider()

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Failure Prediction",
        "What-if Simulation",
        "Causal Discovery",
        "Causal Effect Analysis"
    ]
)

if page == "Dashboard":
    st.header("System Overview")

    col1, col2, col3 = st.columns(3)

    api_status = get_api_status()

    with col1:
        st.metric("AI Model", "XGBoost")
    with col2:
        st.metric("Causal Algorithm", "PC Algorithm")
    with col3:
        st.metric(
            "Backend Status",
            api_status.get("status", "Unknown")
        )

    st.divider()

    st.subheader("Welcome to CausalTwin")

    st.write("""
    CausalTwin is an AI-powered predictive maintenance platform.

    It helps users:

    - Predict machine failure probability.
    - Simulate machine operating conditions.
    - Discover relationships between sensor variables.
    - Estimate causal effects of machine parameters.
    """)


elif page == "Failure Prediction":
    st.header("🔍 Machine Failure Prediction")

    st.write(
        "Enter machine sensor readings to predict "
        "the probability of machine failure."
    )

    st.divider()

    with st.form("prediction_form"):

        st.subheader("Machine Configuration")

        machine_type = st.selectbox(
            "Machine Type",
            ["L", "M", "H"]
        )

        st.subheader("Sensor Parameters")

        col1, col2 = st.columns(2)

        with col1:
            air_temp = st.number_input(
                "Air Temperature (K)",
                min_value=295.3,
                max_value=304.5,
                value=300.1,
                step=0.1
            )

            rot_speed = st.number_input(
                "Rotational Speed (RPM)",
                min_value=1168,
                max_value=2886,
                value=1503
            )

            tool_wear = st.number_input(
                "Tool Wear (minutes)",
                min_value=0,
                max_value=253,
                value=108
            )

        with col2:
            process_temp = st.number_input(
                "Process Temperature (K)",
                min_value=305.7,
                max_value=313.8,
                value=310.1,
                step=0.1
            )

            torque = st.number_input(
                "Torque (Nm)",
                min_value=3.8,
                max_value=76.6,
                value=40.1,
                step=0.1
            )

        submitted = st.form_submit_button(
            "Predict Machine Failure",
            use_container_width=True
        )

    if submitted:
        try:
            from api_client import predict_failure

            result = predict_failure(
                air_temp,
                process_temp,
                rot_speed,
                torque,
                tool_wear,
                machine_type
            )

            probability = result[
                "Failure Probability (%)"
            ]

            st.divider()
            st.subheader("Prediction Results")

            st.metric(
                "Failure Probability",
                f"{probability}%"
            )

            st.progress(
                min(max(probability / 100, 0.0), 1.0)
            )

            if probability >= 50:
                st.error("High predicted failure risk")
            elif probability >= 10:
                st.warning("Moderate predicted failure risk")
            else:
                st.success("Low predicted failure risk")

        except Exception as error:
            st.error(f"Prediction failed: {error}")


elif page == "What-if Simulation":
    import plotly.graph_objects as go
    from api_client import what_if_simulation

    st.header("🔬 What-if Simulation")

    st.write(
        "Compare machine failure risk under baseline "
        "and modified operating conditions."
    )

    st.divider()

    with st.form("what_if_form"):

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Baseline Conditions")

            b_type = st.selectbox("Machine Type", ["L", "M", "H"], key="b_type")
            b_air = st.number_input("Air Temperature (K)", 295.3, 304.5, 300.1, key="b_air")
            b_process = st.number_input("Process Temperature (K)", 305.7, 313.8, 310.1, key="b_process")
            b_speed = st.number_input("Rotational Speed (RPM)", 1168, 2886, 1503, key="b_speed")
            b_torque = st.number_input("Torque (Nm)", 3.8, 76.6, 40.1, key="b_torque")
            b_wear = st.number_input("Tool Wear (minutes)", 0, 253, 108, key="b_wear")

        with col2:
            st.subheader("Modified Conditions")

            m_type = st.selectbox("Machine Type", ["L", "M", "H"], key="m_type")
            m_air = st.number_input("Air Temperature (K)", 295.3, 304.5, 300.1, key="m_air")
            m_process = st.number_input("Process Temperature (K)", 305.7, 313.8, 310.1, key="m_process")
            m_speed = st.number_input("Rotational Speed (RPM)", 1168, 2886, 1503, key="m_speed")
            m_torque = st.number_input("Torque (Nm)", 3.8, 76.6, 60.0, key="m_torque")
            m_wear = st.number_input("Tool Wear (minutes)", 0, 253, 108, key="m_wear")

        submitted = st.form_submit_button(
            "Compare Scenarios",
            use_container_width=True
        )

    if submitted:
        baseline = {
            "air_temp": b_air,
            "process_temp": b_process,
            "rot_speed": b_speed,
            "torque": b_torque,
            "tool_wear": b_wear,
            "machine_type": b_type
        }

        modified = {
            "air_temp": m_air,
            "process_temp": m_process,
            "rot_speed": m_speed,
            "torque": m_torque,
            "tool_wear": m_wear,
            "machine_type": m_type
        }

        try:
            result = what_if_simulation(baseline, modified)

            baseline_risk = result["Baseline Failure Probability (%)"]
            modified_risk = result["Modified Failure Probability (%)"]
            difference = result["Change in Risk (percentage points)"]

            st.divider()
            st.subheader("Simulation Results")

            c1, c2, c3 = st.columns(3)

            c1.metric("Baseline Risk", f"{baseline_risk}%")
            c2.metric("Modified Risk", f"{modified_risk}%")
            c3.metric(
                "Risk Change",
                f"{difference:+.2f} pp",
                delta=f"{difference:+.2f} percentage points"
            )

            fig = go.Figure(data=[
                go.Bar(
                    x=["Baseline", "Modified"],
                    y=[baseline_risk, modified_risk],
                    text=[f"{baseline_risk}%", f"{modified_risk}%"],
                    textposition="auto"
                )
            ])

            fig.update_layout(
                title="Machine Failure Risk Comparison",
                xaxis_title="Operating Scenario",
                yaxis_title="Predicted Failure Probability (%)",
                yaxis_range=[0, 100]
            )

            st.plotly_chart(fig, use_container_width=True)

            st.info(
                "These values are model predictions under the "
                "specified conditions, not proof of causal effects."
            )

        except Exception as error:
            st.error(f"Simulation failed: {error}")



elif page == "Causal Discovery":
    import math
    import plotly.graph_objects as go
    from api_client import get_causal_discovery

    st.header("🧬 Causal Discovery")

    st.write(
        "Explore relationships between machine sensor "
        "variables discovered using the PC Algorithm."
    )

    st.divider()

    if st.button("Discover Relationships", use_container_width=True):

        try:
            result = get_causal_discovery()

            variables = result["Variables"]
            relationships = result["Discovered Relationships"]

            st.subheader("Discovery Summary")

            col1, col2, col3 = st.columns(3)

            col1.metric("Algorithm", result["Algorithm"])
            col2.metric("Variables", len(variables))
            col3.metric("Relationships", len(relationships))

            st.divider()
            st.subheader("Discovered Causal Graph")

            # Circular node positions
            positions = {}

            for i, variable in enumerate(variables):
                angle = 2 * math.pi * i / len(variables)

                positions[variable] = (
                    math.cos(angle),
                    math.sin(angle)
                )

            fig = go.Figure()

            # Draw relationships
            for edge in relationships:

                source = edge["Source"]
                target = edge["Target"]
                relationship = edge["Relationship"]

                x0, y0 = positions[source]
                x1, y1 = positions[target]

                if relationship == "Undirected":
                    dash_style = "solid"
                elif relationship == "Directed":
                    dash_style = "solid"
                else:
                    dash_style = "dash"

                fig.add_trace(go.Scatter(
                    x=[x0, x1],
                    y=[y0, y1],
                    mode="lines",
                    line=dict(
                        color="gray",
                        width=2,
                        dash=dash_style
                    ),
                    hoverinfo="text",
                    text=[relationship, relationship],
                    showlegend=False
                ))

                # Add arrow only for directed relationships
                if relationship == "Directed":
                    fig.add_annotation(
                        x=x1,
                        y=y1,
                        ax=x0,
                        ay=y0,
                        xref="x",
                        yref="y",
                        axref="x",
                        ayref="y",
                        showarrow=True,
                        arrowhead=2,
                        arrowsize=1.5,
                        arrowwidth=2,
                        arrowcolor="gray"
                    )

            # Draw sensor nodes
            node_x = [positions[v][0] for v in variables]
            node_y = [positions[v][1] for v in variables]

            fig.add_trace(go.Scatter(
                x=node_x,
                y=node_y,
                mode="markers+text",
                text=variables,
                textposition="top center",
                marker=dict(
                    size=35,
                    color="royalblue",
                    line=dict(width=2, color="white")
                ),
                hovertext=variables,
                hoverinfo="text",
                showlegend=False
            ))

            fig.update_layout(
                title="PC Algorithm - Discovered Relationships",
                showlegend=False,
                height=550,
                xaxis=dict(visible=False),
                yaxis=dict(visible=False),
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=20, r=20, t=60, b=20)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.subheader("Discovered Relationships")

            if relationships:
                st.dataframe(
                    relationships,
                    use_container_width=True
                )
            else:
                st.info("No relationships were discovered.")

            st.caption(
                "Undirected edges indicate that the PC algorithm "
                "did not determine a direction. These are exploratory "
                "statistical relationships, not proof of causation."
            )

        except Exception as error:
            st.error(f"Causal discovery failed: {error}")




elif page == "Causal Effect Analysis":
    import plotly.graph_objects as go
    import pandas as pd

    st.header("🧪 Causal Effect Analysis")

    st.write(
        "Analyze individual and simultaneous sensor "
        "interventions on machine failure."
    )

    st.info(
        "Estimates depend on the assumed causal graph and "
        "statistical model. They are not experimentally verified."
    )

    individual_tab, combined_tab = st.tabs([
        "Individual Treatment Effects",
        "Combined Treatment Effects"
    ])

    # ==========================================
    # INDIVIDUAL TREATMENT EFFECTS
    # ==========================================

    with individual_tab:

        st.subheader("Individual Sensor Impact")

        st.write(
            "Estimate the effect of changing each sensor "
            "parameter independently."
        )

        if st.button(
            "Analyze All Five Parameters",
            use_container_width=True
        ):

            try:
                result = get_all_causal_effects()
                results = result["Results"]

                st.session_state["individual_results"] = results

            except Exception as error:
                st.error(f"Analysis failed: {error}")

        if "individual_results" in st.session_state:

            results = st.session_state["individual_results"]

            table_data = []

            for item in results:
                ci = item[
                    "95% Confidence Interval (percentage points)"
                ]

                table_data.append({
                    "Parameter": item["Treatment"],
                    "Baseline": item["Control Value"],
                    "Intervention": item["Treatment Value"],
                    "Unit": item["Unit"],
                    "Effect (pp)": item[
                        "Estimated Effect (percentage points)"
                    ],
                    "Lower CI": ci[0],
                    "Upper CI": ci[1]
                })

            df_results = pd.DataFrame(table_data)

            st.divider()
            st.subheader("Individual Effect Results")

            st.dataframe(
                df_results,
                use_container_width=True,
                hide_index=True
            )

            fig = go.Figure()

            fig.add_trace(go.Bar(
                x=df_results["Parameter"],
                y=df_results["Effect (pp)"],
                text=[
                    f"{value:+.2f} pp"
                    for value in df_results["Effect (pp)"]
                ],
                textposition="outside",
                error_y=dict(
                    type="data",
                    symmetric=False,
                    array=(
                        df_results["Upper CI"]
                        - df_results["Effect (pp)"]
                    ),
                    arrayminus=(
                        df_results["Effect (pp)"]
                        - df_results["Lower CI"]
                    )
                )
            ))

            fig.update_layout(
                title="Individual Treatment Effects",
                xaxis_title="Sensor Parameter",
                yaxis_title="Change in Failure Risk (pp)",
                height=450
            )

            fig.add_hline(
                y=0,
                line_dash="dash",
                line_color="gray"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.caption(
                "Error bars represent 95% HC3 robust confidence intervals."
            )

    # ==========================================
    # COMBINED TREATMENT EFFECTS
    # ==========================================

    with combined_tab:

        st.subheader("Combined Sensor Intervention")

        st.write(
            "Change two or more sensor parameters simultaneously "
            "and estimate their joint effect."
        )

        parameter_config = {
            "Torque": {
                "unit": "Nm",
                "min": 3.8,
                "max": 76.6,
                "baseline": 40.0,
                "modified": 50.0
            },
            "ToolWear": {
                "unit": "minutes",
                "min": 0,
                "max": 253,
                "baseline": 100.0,
                "modified": 150.0
            },
            "RotSpeed": {
                "unit": "RPM",
                "min": 1168,
                "max": 2886,
                "baseline": 1500.0,
                "modified": 1700.0
            },
            "AirTemp": {
                "unit": "K",
                "min": 295.3,
                "max": 304.5,
                "baseline": 300.0,
                "modified": 301.0
            },
            "ProcessTemp": {
                "unit": "K",
                "min": 305.7,
                "max": 313.8,
                "baseline": 310.0,
                "modified": 311.0
            }
        }

        with st.form("combined_treatment_form"):

            selected_parameters = st.multiselect(
                "Select parameters to change",
                options=list(parameter_config.keys()),
                default=["Torque", "ToolWear"]
            )

            st.divider()

            control_values = {}
            treatment_values = {}

            col1, col2 = st.columns(2)

            for parameter in selected_parameters:

                config = parameter_config[parameter]

                with col1:
                    control_values[parameter] = st.number_input(
                        f"{parameter} Baseline ({config['unit']})",
                        min_value=float(config["min"]),
                        max_value=float(config["max"]),
                        value=float(config["baseline"]),
                        key=f"combined_control_{parameter}"
                    )

                with col2:
                    treatment_values[parameter] = st.number_input(
                        f"{parameter} Intervention ({config['unit']})",
                        min_value=float(config["min"]),
                        max_value=float(config["max"]),
                        value=float(config["modified"]),
                        key=f"combined_treatment_{parameter}"
                    )

            submitted = st.form_submit_button(
                "Estimate Combined Effect",
                use_container_width=True
            )

        if submitted:

            if len(selected_parameters) < 2:
                st.warning(
                    "Please select at least two parameters."
                )

            elif any(
                control_values[p] == treatment_values[p]
                for p in selected_parameters
            ):
                st.warning(
                    "Each selected parameter must have different "
                    "baseline and intervention values."
                )

            else:
                try:
                    result = get_combined_effect(
                        control_values,
                        treatment_values
                    )

                    effect = result[
                        "Estimated Joint Effect (percentage points)"
                    ]

                    ci = result[
                        "95% Confidence Interval (percentage points)"
                    ]

                    st.session_state["combined_result"] = result

                except Exception as error:
                    st.error(
                        f"Combined analysis failed: {error}"
                    )

        if "combined_result" in st.session_state:

            result = st.session_state["combined_result"]

            effect = result[
                "Estimated Joint Effect (percentage points)"
            ]

            ci = result[
                "95% Confidence Interval (percentage points)"
            ]

            st.divider()
            st.subheader("Combined Analysis Results")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Joint Effect",
                f"{effect:+.2f} pp"
            )

            c2.metric(
                "Lower 95% CI",
                f"{ci[0]:.2f} pp"
            )

            c3.metric(
                "Upper 95% CI",
                f"{ci[1]:.2f} pp"
            )

            st.write("**Changed Parameters**")

            for parameter in result["Changed Variables"]:
                baseline = result["Control Values"][parameter]
                modified = result["Treatment Values"][parameter]

                st.write(
                    f"- {parameter}: {baseline} → {modified}"
                )

            fig = go.Figure()

            fig.add_trace(go.Bar(
                x=["Combined Intervention"],
                y=[effect],
                text=[f"{effect:+.2f} pp"],
                textposition="outside",
                error_y=dict(
                    type="data",
                    symmetric=False,
                    array=[ci[1] - effect],
                    arrayminus=[effect - ci[0]]
                )
            ))

            fig.add_hline(
                y=0,
                line_dash="dash",
                line_color="gray"
            )

            fig.update_layout(
                title="Joint Treatment Effect",
                yaxis_title="Change in Failure Risk (pp)",
                height=400
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.warning(
                "This is a joint linear-regression estimate under "
                "the assumed model. It is not proof of a real-world "
                "causal intervention effect."
            )

