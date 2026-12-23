import streamlit as st
from dashboard.planet import render_planet

st.set_page_config(
    page_title="EcoWorld AI",
    layout="wide"
)

st.title("EcoWorld AI")
st.caption("Interactive 3D Environmental Simulation")

render_planet()