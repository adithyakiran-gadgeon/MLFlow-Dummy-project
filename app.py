"""
GenAI Summarizer - Streamlit Web UI
Interactive web interface for text summarization with Groq LLM.
"""

import streamlit as st
import json
import time
import sys
from pathlib import Path
from datetime import datetime
import logging

# Ensure the project root is in sys.path for package imports
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT.parent))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set page config
st.set_page_config(
    page_title="GenAI Summarizer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Import summarizer
try:
    from genai_research_assistant.summarizer import Summarizer
    from genai_research_assistant.config import GROQ_API_KEY, GROQ_MODEL, LLM_PROVIDER, OLLAMA_MODEL
except ImportError as e:
    st.error(f"❌ Failed to import summarizer module: {e}")
    st.stop()

# Initialize session state
if "summarizer" not in st.session_state:
    try:
        # Check for API key validity if using Groq
        if LLM_PROVIDER == "groq":
            if not GROQ_API_KEY:
                st.error("❌ GROQ_API_KEY not configured. Please check your .env file.")
                st.stop()
            elif GROQ_API_KEY.startswith("sk-"):
                st.warning("⚠️ Your GROQ_API_KEY appears to be an OpenAI key (starts with sk-). Groq keys usually start with gsk_. This may cause 401 errors.")
        
        st.session_state.summarizer = Summarizer()
        st.session_state.results_history = []
    except Exception as e:
        st.error(f"❌ Failed to initialize summarizer: {e}")
        st.stop()

if "show_json" not in st.session_state:
    st.session_state.show_json = False

if "show_metrics" not in st.session_state:
    st.session_state.show_metrics = False


# =====================================================
# HEADER
# =====================================================

st.markdown("# 🤖 GenAI Summarizer")
st.markdown("Transform long texts into concise, high-quality summaries powered by Groq LLM")

# Info banner
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Provider", LLM_PROVIDER.capitalize())
with col2:
    model_name = st.session_state.summarizer.model_id
    st.metric("Model", model_name.split("/")[-1] if "/" in model_name else model_name)
with col3:
    st.metric("Status", "🟢 Ready")
with col4:
    if LLM_PROVIDER == "groq":
        st.metric("API", "Connected" if not GROQ_API_KEY.startswith("sk-") else "⚠️ Key Issue")
    else:
        st.metric("Mode", "Local")

st.divider()

# =====================================================
# SIDEBAR - CONFIGURATION
# =====================================================

with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Summarization style
    style = st.selectbox(
        "📝 Summarization Style",
        options=["concise", "detailed", "bullet_points", "executive_summary"],
        help="Choose how the summary should be formatted"
    )
    
    st.markdown("---")
    
    # Number of iterations
    num_iterations = st.slider(
        "🔄 Refinement Iterations",
        min_value=1,
        max_value=3,
        value=1,
        help="1 = single pass, 2+ = iterative refinement"
    )
    
    st.markdown("---")
    
    # Model parameters
    st.subheader("🎛️ Model Parameters")
    
    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="Lower = more deterministic, Higher = more creative"
    )
    
    top_p = st.slider(
        "Top-P",
        min_value=0.0,
        max_value=1.0,
        value=0.9,
        step=0.1,
        help="Nucleus sampling parameter"
    )
    
    max_tokens = st.slider(
        "Max Tokens",
        min_value=256,
        max_value=2048,
        value=1024,
        step=256,
        help="Maximum tokens in summary"
    )
    
    st.markdown("---")
    
    # MLflow logging
    log_to_mlflow = st.checkbox(
        "📊 Log to MLflow",
        value=True,
        help="Track results in MLflow dashboard"
    )
    
    st.markdown("---")
    
    # Custom prompt
    with st.expander("🎯 Custom System Prompt"):
        custom_prompt = st.text_area(
            "Define your own system prompt (optional)",
            height=100,
            placeholder="You are a professional summarizer...",
            help="Leave empty to use default prompt"
        )
    
    st.markdown("---")
    
    # Info
    st.info(
        "📌 Tips:\n"
        "• Start with concise style for quick summaries\n"
        "• Use 2+ iterations for refinement\n"
        "• Lower temperature for consistency\n"
        "• MLflow tracks all metrics & artifacts"
    )


# =====================================================
# MAIN CONTENT
# =====================================================

# Create two columns for input and output
input_col, output_col = st.columns([1, 1], gap="large")

with input_col:
    st.subheader("📥 Input Text")
    
    input_text = st.text_area(
        "Paste your text to summarize:",
        height=300,
        placeholder="Enter long text here... (articles, documents, research papers, etc.)",
        label_visibility="collapsed"
    )
    
    # Input info
    if input_text:
        input_chars = len(input_text)
        input_words = len(input_text.split())
        col1, col2 = st.columns(2)
        with col1:
            st.caption(f"📊 Characters: {input_chars:,}")
        with col2:
            st.caption(f"📊 Words: {input_words:,}")

# =====================================================
# SUMMARIZE BUTTON
# =====================================================

col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    summarize_button = st.button(
        "✨ Summarize",
        use_container_width=True,
        type="primary",
        disabled=not input_text
    )

# =====================================================
# SUMMARIZATION LOGIC
# =====================================================

if summarize_button and input_text:
    with st.spinner("⏳ Summarizing... This may take a moment..."):
        try:
            # Perform summarization
            result = st.session_state.summarizer.summarize(
                text=input_text,
                style=style,
                num_iterations=num_iterations,
                system_prompt=custom_prompt if custom_prompt else None,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
            )
            
            # Store in history
            st.session_state.results_history.append({
                "timestamp": datetime.now().isoformat(),
                "result": result
            })
            
            # Log to MLflow if enabled
            if log_to_mlflow:
                try:
                    st.session_state.summarizer.log_to_mlflow(
                        result,
                        run_name=f"ui_summarization_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                    )
                    st.success("✅ Logged to MLflow")
                except Exception as e:
                    st.warning(f"⚠️ Could not log to MLflow: {str(e)}")
            
            st.session_state.last_result = result
            st.session_state.show_results = True
        
        except Exception as e:
            st.error(f"❌ Error during summarization: {str(e)}")
            logger.error(f"Summarization error: {e}", exc_info=True)

# =====================================================
# RESULTS DISPLAY
# =====================================================

if hasattr(st.session_state, "show_results") and st.session_state.show_results:
    result = st.session_state.last_result
    
    with output_col:
        st.subheader("📤 Summary")
        
        # Display summary with styling
        summary_container = st.container(border=True)
        summary_container.markdown(result.final_summary)
        
        # Summary stats
        output_chars = len(result.final_summary)
        output_words = len(result.final_summary.split())
        compression_ratio = len(result.input_text) / (len(result.final_summary) + 0.001)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Output Chars", f"{output_chars:,}")
        with col2:
            st.metric("Output Words", f"{output_words:,}")
        with col3:
            st.metric("Compression", f"{compression_ratio:.1f}x")
    
    # =====================================================
    # METRICS TAB
    # =====================================================
    
    st.divider()
    
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Metrics", "🔄 Iterations", "📋 JSON", "💾 Download"])
    
    with tab1:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "⏱️ Duration",
                f"{result.total_duration_ms:.0f}ms",
                help="Total execution time"
            )
        
        with col2:
            st.metric(
                "🔤 Total Tokens",
                f"{result.total_tokens:,}",
                help=f"Input: {result.total_input_tokens} | Output: {result.total_output_tokens}"
            )
        
        with col3:
            st.metric(
                "📥 Input Tokens",
                f"{result.total_input_tokens:,}",
                help="Tokens used for input"
            )
        
        with col4:
            st.metric(
                "📤 Output Tokens",
                f"{result.total_output_tokens:,}",
                help="Tokens used for output"
            )
        
        st.markdown("---")
        
        # Model information
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🤖 Model Info")
            model_info = f"""
            **Model:** {result.model_id}
            **Style:** {result.style}
            **Iterations:** {result.num_iterations}
            """
            st.markdown(model_info)
        
        with col2:
            st.subheader("⚙️ Parameters")
            params_info = f"""
            **Temperature:** {result.model_parameters['temperature']}
            **Top-P:** {result.model_parameters['top_p']}
            **Max Tokens:** {result.model_parameters['max_tokens']}
            """
            st.markdown(params_info)
        
        # Event timings
        if result.event_timings:
            st.subheader("⏲️ Event Timing Breakdown")
            timing_data = []
            for event in result.event_timings:
                timing_data.append({
                    "Event": event["event"],
                    "Duration (ms)": f"{event['duration_ms']:.2f}"
                })
            st.dataframe(timing_data, use_container_width=True)
    
    with tab2:
        if result.num_iterations > 1:
            st.subheader("📈 Iteration Results")
            
            for iter_result in result.iteration_results:
                with st.expander(f"Iteration {iter_result.iteration}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric(
                            "Input Tokens",
                            iter_result.input_tokens
                        )
                    
                    with col2:
                        st.metric(
                            "Output Tokens",
                            iter_result.output_tokens
                        )
                    
                    with col3:
                        st.metric(
                            "Duration (ms)",
                            f"{iter_result.duration_ms:.0f}"
                        )
                    
                    st.markdown("**Summary:**")
                    st.markdown(iter_result.summary)
        else:
            st.info("ℹ️ Only 1 iteration was used. Use 2+ iterations to see refinement steps.")
    
    with tab3:
        st.subheader("📋 JSON Output")
        
        json_output = Summarizer.result_to_json(result)
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            if st.button("📋 Copy JSON to Clipboard"):
                st.success("✅ Copy the text below")
        
        with col2:
            if st.button("⬇️ Download as JSON"):
                st.download_button(
                    label="Download JSON",
                    data=json_output,
                    file_name=f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
        
        st.code(json_output, language="json")
    
    with tab4:
        st.subheader("💾 Download Results")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.download_button(
                label="📄 Summary (TXT)",
                data=result.final_summary,
                file_name=f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        with col2:
            st.download_button(
                label="📋 Input (TXT)",
                data=result.input_text,
                file_name=f"input_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        with col3:
            st.download_button(
                label="📊 JSON",
                data=json_output,
                file_name=f"result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        # Download all iterations
        if result.num_iterations > 1:
            st.markdown("---")
            iterations_text = "\n\n".join([
                f"=== Iteration {r.iteration} ===\n{r.summary}"
                for r in result.iteration_results
            ])
            st.download_button(
                label="📚 All Iterations (TXT)",
                data=iterations_text,
                file_name=f"all_iterations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True
            )

# =====================================================
# FOOTER
# =====================================================

st.divider()

footer_col1, footer_col2, footer_col3 = st.columns(3)

with footer_col1:
    st.markdown(f"**Model:** {st.session_state.summarizer.model_id}")

with footer_col2:
    st.markdown(f"**Results Tracked:** {len(st.session_state.results_history)}")

with footer_col3:
    st.markdown("📊 [View MLflow Dashboard](http://localhost:5000)")

st.caption("GenAI Summarizer v2.0 | Powered by Groq LLM & MLflow")
