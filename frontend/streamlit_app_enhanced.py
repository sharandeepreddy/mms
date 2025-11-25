# streamlit_app.py

import io
import os
import requests
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from pathlib import Path

# RAG and LLM imports
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

st.set_page_config(
    page_title="Rotating Machine Fault Classification",
    layout="wide",
    initial_sidebar_state="expanded",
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
    .ai-insight-box {
        background-color: #e7f3ff;
        border: 2px solid #b3d7ff;
        border-radius: 10px;
        padding: 20px;
        margin-top: 20px;
    }
    .ai-insight-header {
        color: #0066cc;
        font-size: 18px;
        font-weight: 600;
        margin-bottom: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ======================================
#        CONFIG – API ENDPOINT
# ======================================

BACKEND_BASE_URL = "http://127.0.0.1:8000"
ENDPOINTS = {
    "Dual-Branch 1D CNN": "/predict/dual_branch",
    "Dual-Branch InceptionTime": "/predict/inceptiontime",
    "MiniROCKET + Ridge (waveform only)": "/predict/minirocket_waveform",
    "MiniROCKET + Ridge (FFT only)": "/predict/minirocket_fft",
    "MiniROCKET + Ridge (waveform + FFT fusion)": "/predict/minirocket_fusion",
}


# ======================================
#        Knowledge Base for RAG
# ======================================

FAULT_KNOWLEDGE = {
    "normal": {
        "description": "The machine is operating normally with no detected faults.",
        "characteristics": [
            "Vibration levels are low and consistent across all axes",
            "FFT spectrum shows dominant frequency at 1X running speed with minimal harmonics",
            "No unusual peaks or sidebands in the frequency spectrum"
        ],
        "recommendations": [
            "Continue regular monitoring schedule",
            "Perform routine lubrication as per schedule",
            "Document baseline vibration levels for future comparison",
            "Maintain cleanliness of machine and surrounding area"
        ]
    },
    "bearing_fault": {
        "description": "A bearing fault has been detected. Bearings are critical components that support rotating shafts.",
        "characteristics": [
            "High-frequency vibration components (typically 500Hz-20kHz)",
            "Bearing characteristic frequencies (BPFO, BPFI, BSF, FTF)",
            "Increased noise levels (grinding, squealing, or rumbling)",
            "Elevated temperature at bearing housing"
        ],
        "causes": [
            "Inadequate or contaminated lubrication",
            "Misalignment causing uneven load distribution",
            "Fatigue from prolonged operation",
            "Contamination from dirt, moisture, or debris"
        ],
        "recommendations": [
            "IMMEDIATE: Check and replenish lubrication, monitor temperature closely",
            "SHORT-TERM: Order replacement bearings, schedule maintenance window",
            "Plan bearing replacement before catastrophic failure",
            "Inspect shaft and housing for damage during replacement",
            "Perform root cause analysis on failed bearing"
        ],
        "severity": "HIGH - Can lead to catastrophic failure if not addressed"
    },
    "unbalance_fault": {
        "description": "Mass unbalance detected. The center of mass doesn't coincide with the center of rotation.",
        "characteristics": [
            "Dominant vibration at 1X running speed",
            "Vibration increases with speed (proportional to speed squared)",
            "Radial vibration typically greater than axial",
            "Smooth, sinusoidal vibration waveform"
        ],
        "causes": [
            "Manufacturing tolerances and defects",
            "Uneven material buildup (fouling, deposits)",
            "Material loss (erosion, corrosion, breakage)",
            "Loose or missing balance weights",
            "Bent shaft"
        ],
        "recommendations": [
            "Reduce operating speed if vibration is severe",
            "Check for visible damage or missing parts",
            "Inspect for material buildup on rotor",
            "Perform single-plane or two-plane balancing",
            "Clean rotor if deposits are present"
        ],
        "severity": "MEDIUM - Can cause accelerated wear and secondary damage"
    },
    "misalignment_fault": {
        "description": "Shaft misalignment detected. The shafts or couplings are not properly aligned.",
        "characteristics": [
            "Strong 2X vibration component (twice running speed)",
            "High axial vibration levels",
            "Coupling wear and heating",
            "1X and 2X components both elevated"
        ],
        "causes": [
            "Improper installation or setup",
            "Thermal growth during operation",
            "Foundation settling or movement",
            "Soft foot condition",
            "Pipe strain on equipment"
        ],
        "recommendations": [
            "Check coupling condition immediately",
            "Verify and correct soft foot condition",
            "Perform laser or dial indicator alignment",
            "Account for thermal growth in alignment",
            "Verify pipe strain is relieved before alignment"
        ],
        "severity": "HIGH - Causes bearing failures, seal leakage, and coupling damage"
    }
}


def load_knowledge_base():
    """Load the knowledge base markdown file."""
    kb_path = Path(__file__).parent / "knowledge_base.md"
    if kb_path.exists():
        with open(kb_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


# ======================================
#        Groq LLM Integration
# ======================================

def get_groq_client():
    """Initialize Groq client with API key from sidebar or environment."""
    api_key = st.session_state.get("groq_api_key") or os.getenv("GROQ_API_KEY")
    if api_key and GROQ_AVAILABLE:
        return Groq(api_key=api_key)
    return None


def generate_ai_insights(prediction_result: dict, probabilities: dict, model_used: str) -> str:
    """Generate AI-powered insights using Groq."""
    client = get_groq_client()
    
    if not client:
        return None
    
    fault_type = prediction_result["predicted_class"]
    fault_info = FAULT_KNOWLEDGE.get(fault_type, {})
    knowledge_base = load_knowledge_base()
    
    # Build context from knowledge base
    context = f"""
## Fault Information:
- Detected Fault: {fault_type.replace('_', ' ').title()}
- Description: {fault_info.get('description', 'N/A')}
- Severity: {fault_info.get('severity', 'N/A')}

## Prediction Confidence:
{chr(10).join([f"- {k.replace('_', ' ').title()}: {v*100:.1f}%" for k, v in probabilities.items()])}

## Knowledge Base Reference:
{knowledge_base[:3000]}  # Truncate for context window
"""
    
    prompt = f"""You are an expert rotating machinery diagnostic assistant. Based on the following fault detection results and knowledge base, provide a detailed analysis and actionable recommendations.

{context}

Please provide:
1. **Analysis Summary**: A brief explanation of what this fault means for the machine
2. **Root Cause Assessment**: Most likely causes based on the fault type
3. **Immediate Actions**: What should be done right now (prioritized list)
4. **Preventive Measures**: How to prevent this issue in the future
5. **Monitoring Recommendations**: What to watch for going forward

Keep the response concise but actionable. Use bullet points for clarity."""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",  # Fast and capable model
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert industrial machinery diagnostic assistant specializing in vibration analysis and predictive maintenance. Provide clear, actionable advice."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_tokens=1000,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating AI insights: {str(e)}"


def generate_chat_response(user_question: str, fault_context: dict) -> str:
    """Generate response to user questions about the fault."""
    client = get_groq_client()
    
    if not client:
        return "Please configure your Groq API key in the sidebar to use the AI chat feature."
    
    knowledge_base = load_knowledge_base()
    
    context = f"""
## Current Diagnosis:
- Fault Type: {fault_context.get('fault_type', 'Unknown')}
- Confidence: {fault_context.get('confidence', 'N/A')}

## Knowledge Base:
{knowledge_base[:4000]}
"""
    
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": f"""You are an expert rotating machinery diagnostic assistant. 
                    Use the following context to answer questions:
                    {context}
                    
                    Be concise, accurate, and provide actionable advice. If you don't know something, say so."""
                },
                {
                    "role": "user",
                    "content": user_question
                }
            ],
            temperature=0.4,
            max_tokens=800,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"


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

    feature_cols = [c for c in df.columns if c not in ("timestamp", "axis")]

    if len(feature_cols) != 1024:
        raise ValueError(
            f"Expected 1024 sample columns, found {len(feature_cols)}. "
            "Header should be: 'timestamp,axis,1,2,...,1024'."
        )

    rows = {}
    for ax in ["X", "Y", "Z"]:
        row_df = df[df["axis"] == ax]
        if row_df.empty:
            raise ValueError(f"No row found for axis {ax}.")
        rows[ax] = row_df.iloc[0][feature_cols].to_numpy(dtype=np.float32)

    stacked_ch_first = np.vstack([rows["X"], rows["Y"], rows["Z"]])
    time_waveform = stacked_ch_first.T

    fft_ch_first = np.abs(np.fft.rfft(stacked_ch_first, axis=1))
    fft_magnitude = fft_ch_first.T

    return time_waveform, fft_magnitude


def call_fastapi_predict(
    time_waveform: np.ndarray,
    fft_magnitude: np.ndarray,
    model_choice: str,
):
    """Call the FastAPI backend with the time_waveform and fft_magnitude."""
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


def display_fault_info(fault_type: str):
    """Display structured fault information."""
    info = FAULT_KNOWLEDGE.get(fault_type, {})
    
    if not info:
        return
    
    with st.expander("📋 Fault Details & Recommendations", expanded=True):
        st.markdown(f"**Description:** {info.get('description', 'N/A')}")
        
        if 'severity' in info:
            severity = info['severity']
            if 'HIGH' in severity:
                st.error(f"⚠️ **Severity:** {severity}")
            elif 'MEDIUM' in severity:
                st.warning(f"⚡ **Severity:** {severity}")
            else:
                st.info(f"ℹ️ **Severity:** {severity}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if 'characteristics' in info:
                st.markdown("**🔍 Characteristics:**")
                for char in info['characteristics']:
                    st.markdown(f"- {char}")
            
            if 'causes' in info:
                st.markdown("**❓ Possible Causes:**")
                for cause in info['causes']:
                    st.markdown(f"- {cause}")
        
        with col2:
            if 'recommendations' in info:
                st.markdown("**✅ Recommendations:**")
                for rec in info['recommendations']:
                    st.markdown(f"- {rec}")


# ======================================
#            Sidebar
# ======================================

with st.sidebar:
    st.header("⚙️ Settings")
    
    st.subheader("🤖 AI Enhancement (Groq)")
    
    if GROQ_AVAILABLE:
        groq_key = st.text_input(
            "Groq API Key",
            type="password",
            value=st.session_state.get("groq_api_key", ""),
            help="Get your free API key from https://console.groq.com"
        )
        if groq_key:
            st.session_state["groq_api_key"] = groq_key
            st.success("✅ API Key configured")
        
        enable_ai = st.checkbox("Enable AI Insights", value=True, help="Generate detailed AI-powered analysis")
        st.session_state["enable_ai"] = enable_ai
    else:
        st.warning("⚠️ Groq not installed. Run: `pip install groq`")
        st.session_state["enable_ai"] = False
    
    st.divider()
    
    st.subheader("📊 Display Options")
    show_charts = st.checkbox("Show Waveform Charts", value=True)
    show_probabilities = st.checkbox("Show All Probabilities", value=True)
    
    st.divider()
    
    st.markdown("""
    ### 🔗 Quick Links
    - [Groq Console](https://console.groq.com)
    - [API Docs](http://localhost:8000/docs)
    """)


# ======================================
#            Streamlit UI
# ======================================

st.title("🔧 Rotating Machine Fault Classification")
st.markdown("*AI-Enhanced Predictive Maintenance System*")

st.markdown("#### Select Model")

model_choice = st.radio(
    "Select model",
    options=list(ENDPOINTS.keys()),
    horizontal=True,
    label_visibility="collapsed",
)

st.markdown("#### Upload Data")
st.write("Upload a CSV containing **one X-Y-Z triplet** in the format:")
st.code(
    "timestamp,axis,1,2,...,1024\n"
    "2025-11-14 16:34:39,X,-69.38,...,223.14\n"
    "2025-11-14 16:34:39,Y,-57.57,...,421.52\n"
    "2025-11-14 16:34:39,Z,-10.13,...,988.96\n",
    language="text",
)

uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

if uploaded_file is not None:
    try:
        bytes_data = uploaded_file.read()
        text = bytes_data.decode("utf-8")
        df = pd.read_csv(io.StringIO(text))

        st.subheader("📄 Preview of Uploaded Data")
        st.dataframe(df.head())

        time_waveform, fft_magnitude = extract_waveform_and_fft_from_df(df)

        st.success(f"✅ Data parsed successfully! Time waveform: `{time_waveform.shape}`, FFT: `{fft_magnitude.shape}`")

        # Show charts if enabled
        if show_charts:
            st.subheader("📈 Time Waveform and FFT per Axis")
            axis_labels = ["X", "Y", "Z"]

            for i, axis_name in enumerate(axis_labels):
                st.markdown(f"### {axis_name}-Axis")
                col_time, col_fft = st.columns(2)

                with col_time:
                    wf_df = pd.DataFrame({
                        "Sample": np.arange(time_waveform.shape[0]),
                        "Amplitude": time_waveform[:, i],
                    })
                    time_chart = (
                        alt.Chart(wf_df)
                        .mark_line()
                        .encode(
                            x=alt.X("Sample:Q", title="Sample"),
                            y=alt.Y("Amplitude:Q", title="Amplitude"),
                        )
                        .properties(width="container", height=300, title=f"Time Waveform ({axis_name})")
                        .interactive()
                    )
                    st.altair_chart(time_chart, use_container_width=True)

                with col_fft:
                    fft_df = pd.DataFrame({
                        "Frequency Bin": np.arange(fft_magnitude.shape[0]),
                        "Magnitude": fft_magnitude[:, i],
                    })
                    fft_chart = (
                        alt.Chart(fft_df)
                        .mark_line()
                        .encode(
                            x=alt.X("Frequency Bin:Q", title="Frequency Bin"),
                            y=alt.Y("Magnitude:Q", title="Magnitude"),
                        )
                        .properties(width="container", height=300, title=f"FFT Magnitude ({axis_name})")
                        .interactive()
                    )
                    st.altair_chart(fft_chart, use_container_width=True)

        st.markdown("---")

        # Prediction button
        col_left, col_center, col_right = st.columns([1, 1, 1])

        with col_center:
            predict_clicked = st.button("🔍 Run Prediction", use_container_width=True)

        if predict_clicked:
            with st.spinner(f"Running {model_choice}..."):
                result = call_fastapi_predict(time_waveform, fft_magnitude, model_choice=model_choice)

            raw_label = result["predicted_class"]
            probabilities = result.get("probabilities", {})

            PRETTY_LABELS = {
                "normal": "Normal",
                "bearing_fault": "BEARING FAULT",
                "unbalance_fault": "UNBALANCE FAULT",
                "misalignment_fault": "MISALIGNMENT FAULT",
            }

            pred_label = PRETTY_LABELS.get(raw_label, raw_label)

            # Display prediction result
            st.markdown("---")
            st.subheader("🎯 Prediction Result")

            if raw_label == "normal":
                st.markdown(
                    '<div class="prediction-box normal-box">✅ Normal condition detected</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="prediction-box fault-box">⚠️ Fault Detected: <b>{pred_label}</b></div>',
                    unsafe_allow_html=True,
                )

            # Show probabilities
            if show_probabilities and probabilities:
                st.markdown("#### Confidence Scores")
                prob_df = pd.DataFrame({
                    "Fault Type": [k.replace("_", " ").title() for k in probabilities.keys()],
                    "Confidence": [v * 100 for v in probabilities.values()]
                })
                
                chart = alt.Chart(prob_df).mark_bar().encode(
                    x=alt.X("Confidence:Q", title="Confidence (%)", scale=alt.Scale(domain=[0, 100])),
                    y=alt.Y("Fault Type:N", sort="-x"),
                    color=alt.condition(
                        alt.datum["Fault Type"] == pred_label.replace("_", " ").title(),
                        alt.value("#ff6b6b"),
                        alt.value("#4dabf7")
                    )
                ).properties(height=200)
                
                st.altair_chart(chart, use_container_width=True)

            # Display fault information
            display_fault_info(raw_label)

            # Generate AI insights
            if st.session_state.get("enable_ai") and st.session_state.get("groq_api_key"):
                st.markdown("---")
                st.subheader("🤖 AI-Powered Analysis")
                
                with st.spinner("Generating AI insights..."):
                    ai_insights = generate_ai_insights(result, probabilities, model_choice)
                
                if ai_insights:
                    st.markdown(
                        f'<div class="ai-insight-box">{ai_insights}</div>',
                        unsafe_allow_html=True,
                    )
                    
                    # Store context for chat
                    st.session_state["fault_context"] = {
                        "fault_type": raw_label,
                        "confidence": f"{max(probabilities.values())*100:.1f}%" if probabilities else "N/A",
                        "model_used": model_choice
                    }

            # AI Chat interface
            if st.session_state.get("enable_ai") and st.session_state.get("groq_api_key"):
                st.markdown("---")
                st.subheader("💬 Ask AI Assistant")
                
                user_question = st.text_input(
                    "Ask a question about the diagnosis or maintenance:",
                    placeholder="e.g., What tools do I need to replace the bearing?"
                )
                
                if user_question:
                    with st.spinner("Thinking..."):
                        fault_context = st.session_state.get("fault_context", {"fault_type": raw_label})
                        response = generate_chat_response(user_question, fault_context)
                    
                    st.markdown("**AI Response:**")
                    st.markdown(response)

    except Exception as e:
        st.error(f"❌ Error: {e}")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #888; font-size: 14px;">
        Rotating Machine Fault Classification System | Powered by ML + Groq AI
    </div>
    """,
    unsafe_allow_html=True,
)
