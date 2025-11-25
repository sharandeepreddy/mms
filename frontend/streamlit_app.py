# streamlit_app.py

import io
import requests
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Rotating Machine Fault Classification",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =======================
#       GLOBAL STYLES
# =======================

st.markdown(
    """
    <style>
    div.stButton > button:first-child {
        background-color: #0066cc;
        color: white;
        padding: 14px 40px;
        border: none;
        border-radius: 8px;
        font-size: 20px;
        font-weight: 600;
        cursor: pointer;
        margin: auto;
        display: block;
    }
    div.stButton > button:first-child:hover {
        background-color: #0052a3;
    }
    .prediction-box {
        padding: 18px;
        border-radius: 10px;
        font-size: 22px;
        font-weight: 600;
        text-align: center;
        margin-top: 20px;
    }
    .normal-box {
        background-color: #d4edda;
        color: #155724;
        border: 2px solid #c3e6cb;
    }
    .fault-box {
        background-color: #f8d7da;
        color: #721c24;
        border: 2px solid #f5c6cb;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ======================================
#        CONFIG – API ENDPOINT
# ======================================

import os
BACKEND_BASE_URL = os.environ.get("BACKEND_BASE_URL", "http://127.0.0.1:8000")
ENDPOINTS = {
    "Dual-Branch 1D CNN": "/predict/dual_branch",
    "Dual-Branch InceptionTime": "/predict/inceptiontime",
    "MiniROCKET + Ridge (waveform only)": "/predict/minirocket_waveform",
    "MiniROCKET + Ridge (FFT only)": "/predict/minirocket_fft",
    "MiniROCKET + Ridge (waveform + FFT fusion)": "/predict/minirocket_fusion",
}
RAG_INGEST_ENDPOINT = "/rag/ingest"
RAG_QUERY_ENDPOINT = "/rag/query"
RAG_RESET_ENDPOINT = "/rag/reset"
RAG_EXPLAIN_FAULT_ENDPOINT = "/rag/explain_fault"


# ======================================
#        Helper Functions
# ======================================


def extract_waveform_and_fft_from_df(df: pd.DataFrame):
    """
    From a dataframe like:

        timestamp,axis,1,2,...,1024
        2025-11-14 16:34:39,X,...
        2025-11-14 16:34:39,Y,...
        2025-11-14 16:34:39,Z,...

    1. Validates that there are rows for axes X, Y, Z.
    2. Drops 'timestamp' (logically; we just ignore it).
    3. Uses 'axis' to order X, Y, Z.
    4. Stacks into channels_last waveform of shape (1024, 3).
    5. Computes FFT magnitudes for each channel:
         - Start with channels_first (3, 1024)
         - Apply np.fft.rfft(..., axis=1) -> (3, 513)
         - Transpose to channels_last (513, 3)

    Returns:
        time_waveform: np.ndarray of shape (1024, 3)
        fft_magnitude: np.ndarray of shape (513, 3)
    """
    required_axes = {"X", "Y", "Z"}

    if "axis" not in df.columns:
        raise ValueError("CSV must contain an 'axis' column.")

    if "timestamp" not in df.columns:
        raise ValueError("CSV must contain a 'timestamp' column.")

    axes_present = set(df["axis"].unique())
    if not required_axes.issubset(axes_present):
        raise ValueError(
            f"CSV must contain at least one row for each of X, Y, Z. "
            f"Found axes: {axes_present}"
        )

    # Feature columns: everything except timestamp and axis
    feature_cols = [c for c in df.columns if c not in ("timestamp", "axis")]

    # Expect 1024 samples per axis
    if len(feature_cols) != 1024:
        raise ValueError(
            f"Expected 1024 sample columns, found {len(feature_cols)}. "
            "Header should be: 'timestamp,axis,1,2,...,1024'."
        )

    # Order rows by axis X, Y, Z
    rows = {}
    for ax in ["X", "Y", "Z"]:
        row_df = df[df["axis"] == ax]
        if row_df.empty:
            raise ValueError(f"No row found for axis {ax}.")
        # Take the first row for this axis
        rows[ax] = row_df.iloc[0][feature_cols].to_numpy(dtype=np.float32)

    # Stack into channels_first: (3, 1024)
    stacked_ch_first = np.vstack([rows["X"], rows["Y"], rows["Z"]])  # (3, 1024)

    # Convert to channels_last for the model: (timesteps, channels) = (1024, 3)
    time_waveform = stacked_ch_first.T  # (1024, 3)

    # FFT magnitude per channel: (3, 1024) -> (3, 513) -> (513, 3)
    fft_ch_first = np.abs(np.fft.rfft(stacked_ch_first, axis=1))  # (3, 513)
    fft_magnitude = fft_ch_first.T  # (513, 3)

    return time_waveform, fft_magnitude


def call_fastapi_predict(
    time_waveform: np.ndarray,
    fft_magnitude: np.ndarray,
    model_choice: str,
):
    """
    Call the FastAPI backend with the time_waveform and fft_magnitude.

    - time_waveform: (1024, 3)
    - fft_magnitude: (513, 3)
    - model_choice: one of the keys in ENDPOINTS

    Note:
      - For the MiniROCKET waveform-only model, fft_magnitude is ignored.
      - For the MiniROCKET FFT-only model, time_waveform is ignored.
      - For the fusion model, both are used.
    """
    endpoint = ENDPOINTS[model_choice]
    url = BACKEND_BASE_URL + endpoint

    payload = {
        "time_waveform": time_waveform.tolist(),
        "fft_magnitude": fft_magnitude.tolist(),
    }

    response = requests.post(url, json=payload)
    if response.status_code != 200:
        raise RuntimeError(
            f"API call failed with status {response.status_code}: {response.text}"
        )

    return response.json()


def call_rag_ingest(file):
    """
    Upload PDF to RAG ingestion endpoint.
    """
    url = BACKEND_BASE_URL + RAG_INGEST_ENDPOINT
    files = {"file": (file.name, file, "application/pdf")}
    response = requests.post(url, files=files)
    if response.status_code != 200:
        raise RuntimeError(f"Ingestion failed: {response.text}")
    return response.json()


def call_rag_query(query_text: str):
    """
    Query the RAG system.
    """
    url = BACKEND_BASE_URL + RAG_QUERY_ENDPOINT
    payload = {"query": query_text}
    response = requests.post(url, json=payload)
    if response.status_code != 200:
        raise RuntimeError(f"Query failed: {response.text}")
    return response.json()


def call_rag_reset():
    """
    Reset the RAG knowledge base.
    """
    url = BACKEND_BASE_URL + RAG_RESET_ENDPOINT
    response = requests.post(url)
    if response.status_code != 200:
        raise RuntimeError(f"Reset failed: {response.text}")
    return response.json()


def call_explain_fault(predicted_class: str, probabilities: dict):
    """
    Get AI explanation for a fault prediction.
    """
    url = BACKEND_BASE_URL + RAG_EXPLAIN_FAULT_ENDPOINT
    payload = {
        "predicted_class": predicted_class,
        "probabilities": probabilities
    }
    response = requests.post(url, json=payload)
    if response.status_code != 200:
        raise RuntimeError(f"Explanation failed: {response.text}")
    return response.json()


# ======================================
#            Streamlit UI
# ======================================

st.title("🔧 Rotating Machine Fault Classification & AI Assistant")

# Knowledge Base Management Section (Collapsible)
with st.expander("📚 Knowledge Base Management", expanded=False):
    st.write("Upload technical manuals or reports (PDF) to enhance AI explanations.")
    
    uploaded_pdf = st.file_uploader("Upload PDF Document", type=["pdf"], key="pdf_uploader")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if uploaded_pdf is not None:
            if st.button("Ingest PDF", use_container_width=True):
                with st.spinner("Ingesting PDF..."):
                    try:
                        result = call_rag_ingest(uploaded_pdf)
                        st.success(f"✅ Ingested {result['chunks_added']} chunks from {result['filename']}")
                    except Exception as e:
                        st.error(f"Ingestion failed: {e}")
    
    with col2:
        if st.button("Reset Knowledge Base", type="secondary", use_container_width=True):
            with st.spinner("Resetting database..."):
                try:
                    call_rag_reset()
                    st.success("Knowledge base has been reset!")
                except Exception as e:
                    st.error(f"Reset failed: {e}")

st.markdown("---")

# Main Fault Classification Section
st.header("🔍 Fault Classification")
st.markdown("#### Select model")

# Model selector
model_choice = st.radio(
    "Select model",
    options=list(ENDPOINTS.keys()),
    horizontal=True,
    label_visibility="collapsed",
)

st.markdown("#### Data")
st.write("Upload a CSV containing **one X-Y-Z triplet** in the format:")
st.code(
    "timestamp,axis,1,2,...,1024\\n"
    "2025-11-14 16:34:39,X,-69.38,...,223.14\\n"
    "2025-11-14 16:34:39,Y,-57.57,...,421.52\\n"
    "2025-11-14 16:34:39,Z,-10.13,...,988.96\\n",
    language="text",
)

uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

if uploaded_file is not None:
    try:
        # Read CSV
        bytes_data = uploaded_file.read()
        text = bytes_data.decode("utf-8")
        df = pd.read_csv(io.StringIO(text))

        st.subheader("Preview of uploaded data")
        st.dataframe(df.head())

        # Extract waveform and FFT
        time_waveform, fft_magnitude = extract_waveform_and_fft_from_df(df)

        st.write("✅ Data parsed successfully!")
        st.write(
            f"Time waveform shape: `{time_waveform.shape}` (expected: `(1024, 3)`)"
        )
        st.write(f"FFT magnitude shape: `{fft_magnitude.shape}` (expected: `(513, 3)`)")

        st.subheader("Time Waveform and FFT per Axis")

        axis_labels = ["X", "Y", "Z"]

        for i, axis_name in enumerate(axis_labels):
            st.markdown(f"### {axis_name}-Axis")

            col_time, col_fft = st.columns(2)

            # -------- TIME WAVEFORM (left) --------
            with col_time:
                wf_df = pd.DataFrame(
                    {
                        "Sample": np.arange(time_waveform.shape[0]),
                        "Amplitude": time_waveform[:, i],
                    }
                )

                time_chart = (
                    alt.Chart(wf_df)
                    .mark_line()
                    .encode(
                        x=alt.X("Sample:Q", title="Sample"),
                        y=alt.Y("Amplitude:Q", title="Amplitude"),
                    )
                    .properties(
                        width="container",
                        height=400,
                        title=f"Time Waveform ({axis_name}-axis)",
                    )
                    .interactive()
                )

                st.altair_chart(time_chart, use_container_width=True)

            # -------- FFT MAGNITUDE (right) --------
            with col_fft:
                fft_df = pd.DataFrame(
                    {
                        "Frequency Bin": np.arange(fft_magnitude.shape[0]),
                        "Magnitude": fft_magnitude[:, i],
                    }
                )

                fft_chart = (
                    alt.Chart(fft_df)
                    .mark_line()
                    .encode(
                        x=alt.X("Frequency Bin:Q", title="Frequency Bin"),
                        y=alt.Y("Magnitude:Q", title="Magnitude"),
                    )
                    .properties(
                        width="container",
                        height=400,
                        title=f"FFT Magnitude ({axis_name}-axis)",
                    )
                    .interactive()
                )

                st.altair_chart(fft_chart, use_container_width=True)

            st.markdown("---")

        col_left, col_center, col_right = st.columns([1, 1, 1])

        with col_center:
            if st.button("Run Prediction", use_container_width=True):
                with st.spinner(f"Calling API ({model_choice}) and running model..."):
                    result = call_fastapi_predict(
                        time_waveform,
                        fft_magnitude,
                        model_choice=model_choice,
                    )

                raw_label = result["predicted_class"]

                # Convert to pretty/human-friendly label
                PRETTY_LABELS = {
                    "normal": "normal",
                    "bearing_fault": "BEARING FAULT",
                    "unbalance_fault": "UNBALANCE FAULT",
                    "misalignment_fault": "MISALIGNMENT FAULT",
                }

                pred_label = PRETTY_LABELS.get(raw_label, raw_label)

                if pred_label.lower() == "normal":
                    st.markdown(
                        '<div class="prediction-box normal-box">✅ Normal condition detected.</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="prediction-box fault-box">⚠️ Fault detected: <b>{pred_label}!</b></div>',
                        unsafe_allow_html=True,
                    )
                
                # Get AI explanation from RAG
                st.markdown("---")
                st.subheader("🤖 AI Assistant Explanation")
                
                with st.spinner("Consulting knowledge base for detailed explanation..."):
                    try:
                        explanation_result = call_explain_fault(
                            raw_label, 
                            result.get("probabilities", {})
                        )
                        
                        st.markdown("**Based on the uploaded technical documentation:**")
                        st.info(explanation_result["explanation"])
                        
                        # Show probabilities
                        if explanation_result.get("probabilities"):
                            st.markdown("**Confidence Scores:**")
                            prob_df = pd.DataFrame([
                                {"Fault Type": k.replace("_", " ").title(), "Probability": f"{v*100:.2f}%"}
                                for k, v in explanation_result["probabilities"].items()
                            ])
                            st.dataframe(prob_df, use_container_width=True, hide_index=True)
                            
                    except Exception as e:
                        st.warning(f"⚠️ Could not retrieve AI explanation. Make sure you have uploaded relevant PDFs to the knowledge base. Error: {e}")

    except Exception as e:
        st.error(f"Error processing file or calling API: {e}")

# Chat with AI Assistant Section
st.markdown("---")
st.header("💬 Chat with AI Assistant")
st.write("Ask questions about rotating machine maintenance, faults, or any topic from your uploaded PDFs.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("Ask a question about the machines..."):
    # Display user message in chat message container
    st.chat_message("user").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response_data = call_rag_query(prompt)
                answer = response_data["answer"]
                st.markdown(answer)
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": answer})
            except Exception as e:
                error_msg = f"Error: {e}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
