import streamlit as st

st.set_page_config(
    page_title="Myntra AI Returns",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Myntra AI Return Fraud Detection System")
st.markdown(
    "Welcome to Myntra's AI-powered return assistant. "
    "Select a user from the sidebar, then navigate to a page using the left menu."
)
st.markdown("---")

st.markdown("""
### Pages
- **My Orders** — View orders and initiate returns
- **Return Chat** — Chat with the AI return assistant
- **My Returns** — View return history and decisions
- **Admin Dashboard** — Analytics, AI decisions, and manual review

### How It Works
1. Select a user from the sidebar (different personas show different behaviors)
2. Go to **My Orders** and click **Return** on an eligible item
3. The **AI chatbot** will ask 1-3 culturally sensitive questions
4. The system delivers an **APPROVE / SOFT_DECLINE / ESCALATE** decision with reasoning
5. Check the **Admin Dashboard** for analytics and manual review of escalated cases
""")

# Initialize sidebar user selection
from frontend.components.sidebar import render_sidebar
render_sidebar()
