import hmac
import streamlit as st
from app.ui import DARK_CFO_CSS


def verify_password(password: str) -> bool:
    """Verify a password against Streamlit Secrets without logging credentials."""
    try:
        correct_password = st.secrets["auth"]["password"]
    except (KeyError, FileNotFoundError):
        raise RuntimeError("Authentication is not configured.")
    return hmac.compare_digest(password.encode("utf-8"), str(correct_password).encode("utf-8"))


def require_authentication():
    """Block access until the correct password is entered."""

    if st.session_state.get("authenticated", False):
        return

    st.markdown(DARK_CFO_CSS, unsafe_allow_html=True)
    st.markdown(
        """
        <div class="login-shell">
          <section class="login-card" aria-label="NexusFinance secure access">
            <div class="brand-mark" aria-hidden="true">N</div>
            <div class="login-brand">NEXUSFINANCE</div>
            <div class="login-product">CFO INTELLIGENCE</div>
            <p class="login-subtitle">Enterprise Financial Intelligence Platform</p>
            <div class="login-divider"></div>
            <div class="secure-label">SECURE ACCESS</div>
            </section>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, center, _ = st.columns([1, 0.9, 1], gap="large")
    with center:
        show_password = st.checkbox("Show password", key="show_login_password")
        with st.form("secure_login"):
            password = st.text_input(
                "Password",
                type="default" if show_password else "password",
                key="login_password",
                autocomplete="current-password",
            )
            submitted = st.form_submit_button("Sign In", width="stretch", type="primary")

        if submitted:
            try:
                valid = verify_password(password)
            except RuntimeError:
                st.error("Authentication is not configured.")
                st.stop()

            if valid:
                st.session_state["authenticated"] = True
                st.session_state.pop("login_password", None)
                st.rerun()
            else:
                st.error("Incorrect password. Access denied.")

        st.markdown(
            '<div class="login-authorized">Authorized Personnel Only</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="login-footer">&copy; NexusFinance | Enterprise Financial Intelligence</div>',
            unsafe_allow_html=True,
        )

    st.stop()


def logout_button():
    """Display a logout control for authenticated users."""

    with st.sidebar:
        if st.button("Logout", icon=":material/logout:", width="stretch"):
            st.session_state["authenticated"] = False
            st.rerun()