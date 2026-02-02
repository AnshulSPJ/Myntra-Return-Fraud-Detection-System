import streamlit as st
import json
from frontend.components.sidebar import render_sidebar

st.set_page_config(page_title="Agent Pipeline - Myntra", page_icon="🔬", layout="wide")
render_sidebar()

st.title("🔬 Agent Pipeline Viewer")
st.caption("Real-time view of how each AI agent processed the last return request")

pipeline_log = st.session_state.get("pipeline_log")

if not pipeline_log:
    st.info("No pipeline data yet. Go to **Return Chat**, initiate a return, and come back here to see the full agent reasoning pipeline.")
    st.page_link("pages/2_Return_Chat.py", label="Go to Return Chat", icon="💬")
    st.stop()

# Summary metrics row
total_time = sum(s.get("elapsed_ms", 0) for s in pipeline_log)
llm_steps = [s for s in pipeline_log if s.get("reasoning_effort") != "none (no LLM)"]
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Steps", len(pipeline_log))
col2.metric("LLM Calls", len(llm_steps))
col3.metric("Total Time", f"{total_time:,} ms")
col4.metric("Avg per LLM Call", f"{total_time // max(len(llm_steps), 1):,} ms")

st.markdown("---")

# Color map for reasoning effort
EFFORT_COLORS = {
    "none (no LLM)": "gray",
    "none": "blue",
    "low": "green",
    "medium": "orange",
    "high": "red",
}

EFFORT_BADGES = {
    "none (no LLM)": "⚪ No LLM",
    "none": "🔵 None (fast)",
    "low": "🟢 Low",
    "medium": "🟠 Medium",
    "high": "🔴 High",
}

for step in pipeline_log:
    effort = step.get("reasoning_effort", "?")
    badge = EFFORT_BADGES.get(effort, effort)
    elapsed = step.get("elapsed_ms", 0)

    with st.expander(
        f"**Step {step['step']}** — {step['agent']}  |  {badge}  |  {elapsed:,} ms",
        expanded=(step["step"] <= 2),
    ):
        # Agent info row
        info_col1, info_col2, info_col3 = st.columns(3)
        info_col1.markdown(f"**Agent:** {step['agent']}")
        info_col2.markdown(f"**Reasoning Effort:** {badge}")
        info_col3.markdown(f"**Time:** {elapsed:,} ms")

        st.markdown("---")

        # Input
        st.markdown("##### Input")
        input_data = step.get("input_summary", {})
        if isinstance(input_data, dict):
            for k, v in input_data.items():
                st.markdown(f"- **{k}:** {v}")
        else:
            st.json(input_data)

        st.markdown("---")

        # Output
        st.markdown("##### Output")
        output_data = step.get("output", {})

        if isinstance(output_data, dict):
            # Highlight key fields for specific agents
            agent_name = step.get("agent", "")

            if "Behavioral" in agent_name:
                risk = output_data.get("risk_level", output_data.get("browsing_risk_level"))
                if risk:
                    st.markdown(f"**Risk Level:** `{risk}`")
                confidence = output_data.get("confidence") or output_data.get("confidence_score")
                if confidence:
                    st.progress(min(float(confidence), 1.0), text=f"Confidence: {confidence}")
                patterns = output_data.get("patterns", output_data.get("behavioral_patterns", []))
                if patterns:
                    st.markdown("**Patterns Detected:**")
                    for p in (patterns if isinstance(patterns, list) else [patterns]):
                        st.markdown(f"  - {p}")

            elif "Reasoning" in agent_name:
                risk = output_data.get("overall_risk_level", output_data.get("risk_level"))
                if risk:
                    st.markdown(f"**Overall Risk:** `{risk}`")
                score = output_data.get("fraud_probability") or output_data.get("risk_score")
                if score is not None:
                    st.progress(min(float(score), 1.0), text=f"Fraud Probability: {score}")
                signals = output_data.get("fraud_signals", [])
                if signals:
                    st.markdown("**Fraud Signals:**")
                    for sig in signals:
                        if isinstance(sig, dict):
                            st.markdown(f"  - **{sig.get('signal', sig.get('name', '?'))}** "
                                        f"(weight: {sig.get('weight', '?')}) — {sig.get('description', sig.get('detail', ''))}")
                        else:
                            st.markdown(f"  - {sig}")
                layers = output_data.get("intelligence_layers", {})
                if layers:
                    st.markdown("**Intelligence Layers:**")
                    for layer_name, layer_data in layers.items():
                        st.markdown(f"  - **{layer_name}:** {layer_data}")

            elif "Conversation" in agent_name:
                msg = output_data.get("message", "")
                if msg:
                    st.chat_message("assistant").write(msg)
                ready = output_data.get("ready_for_decision")
                if ready is not None:
                    st.markdown(f"**Ready for Decision:** {'Yes' if ready else 'No'}")
                options = output_data.get("options")
                if options:
                    st.markdown(f"**Options offered:** {', '.join(options)}")

            elif "Decision" in agent_name:
                decision = output_data.get("decision")
                confidence = output_data.get("confidence_score")
                reasoning = output_data.get("reasoning")
                if decision:
                    color_map = {"APPROVE": "green", "SOFT_DECLINE": "orange", "ESCALATE": "red"}
                    c = color_map.get(decision, "gray")
                    st.markdown(f"### :{c}[{decision}]")
                if confidence is not None:
                    st.progress(min(float(confidence), 1.0), text=f"Confidence: {confidence}")
                if reasoning:
                    st.markdown(f"**Reasoning:** {reasoning}")
                alts = output_data.get("alternatives", [])
                if alts:
                    st.markdown("**Alternatives Offered:**")
                    for a in alts:
                        st.markdown(f"  - {a}")
                window = output_data.get("recommended_return_window")
                if window:
                    st.markdown(f"**Return Window:** {window} days")

            elif "Context" in agent_name:
                for k, v in output_data.items():
                    st.markdown(f"- **{k}:** {v}")

            # Full JSON in a collapsible sub-section
            with st.popover("View Raw JSON"):
                st.json(output_data)
        else:
            st.json(output_data)

# Timeline visualization
st.markdown("---")
st.markdown("### Pipeline Timeline")

timeline_data = []
cumulative = 0
for step in pipeline_log:
    elapsed = step.get("elapsed_ms", 0)
    timeline_data.append({
        "Agent": step["agent"],
        "Start (ms)": cumulative,
        "Duration (ms)": elapsed,
        "Reasoning Effort": step.get("reasoning_effort", "?"),
    })
    cumulative += elapsed

# Simple bar chart using columns
for item in timeline_data:
    bar_col1, bar_col2 = st.columns([1, 3])
    with bar_col1:
        effort = item["Reasoning Effort"]
        badge = EFFORT_BADGES.get(effort, effort)
        st.markdown(f"**{item['Agent']}**  \n{badge}")
    with bar_col2:
        pct = item["Duration (ms)"] / max(total_time, 1)
        st.progress(min(pct, 1.0), text=f"{item['Duration (ms)']:,} ms")
