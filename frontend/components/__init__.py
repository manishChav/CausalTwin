

print("CAUSALTWIN APP IS EXECUTING")
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="CausalTwin | Predictive Maintenance",
    page_icon="🏭",
    layout="wide"
)

# Main title
st.title("🏭 CausalTwin")
st.subheader("AI-Powered Predictive Maintenance & Causal Analysis")

st.markdown("---")

# Sidebar navigation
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

# Dashboard page
if page == "Dashboard":

    st.header("System Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("AI Model", "XGBoost")

    with col2:
        st.metric("Causal Algorithm", "PC Algorithm")

    with col3:
        st.metric("Backend", "FastAPI")

    st.markdown("---")

    st.subheader("Welcome to CausalTwin")

    st.write(
        """
        CausalTwin is an AI-powered predictive maintenance platform.

        It helps users:

        - Predict machine failure probability.
        - Simulate different machine operating conditions.
        - Discover relationships between sensor variables.
        - Estimate causal effects of machine parameters.
        """
    )

elif page == "Failure Prediction":
    st.header("Machine Failure Prediction")
    st.info("Prediction module coming next.")

elif page == "What-if Simulation":
    st.header("What-if Simulation")
    st.info("Simulation module coming next.")

elif page == "Causal Discovery":
    st.header("Causal Discovery")
    st.info("Causal graph module coming next.")

elif page == "Causal Effect Analysis":
    st.header("Causal Effect Analysis")
    st.info("Causal effect module coming next.")
