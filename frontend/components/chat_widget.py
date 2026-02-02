import streamlit as st


def render_chat_history(conversation: list):
    """Render the chat conversation history."""
    for msg in conversation:
        sender = msg.get("sender", "")
        text = msg.get("message_text", msg.get("message", ""))
        if sender == "ai":
            with st.chat_message("assistant", avatar="🤖"):
                st.markdown(text)
                options = msg.get("options_presented") or msg.get("options")
                if options:
                    if isinstance(options, str):
                        import json
                        try:
                            options = json.loads(options)
                        except (json.JSONDecodeError, TypeError):
                            options = None
                    if options and isinstance(options, list):
                        st.markdown("**Quick options:**")
                        for opt in options:
                            st.markdown(f"- {opt}")
        elif sender == "user":
            with st.chat_message("user", avatar="👤"):
                st.markdown(text)
