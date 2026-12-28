
import os
import secrets
import requests
import streamlit as st

from dotenv import load_dotenv

load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="AI Customer Support",
    page_icon="🤖",
    layout="wide"
)


# Environment Configuration
def get_config(key, default=""):
    value = os.getenv(key)

    if value is not None:
        return value

    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


API = get_config(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

API_KEY = get_config("SUPPORT_API_KEY")
ADMIN_PASSWORD = get_config("ADMIN_PASSWORD")

HEADERS = {
    "X-API-Key": API_KEY
}


# Error Handling
def show_api_error(error):

    if isinstance(error, requests.exceptions.HTTPError):

        status_code = error.response.status_code

        st.error(f"HTTP Error: {status_code}")

        if status_code in (401, 403):
            st.warning(
                "Authentication failed. "
                "Check SUPPORT_API_KEY in Render and Streamlit."
            )

        elif status_code == 404:
            st.warning("API endpoint not found.")

        elif status_code == 422:
            st.warning("Invalid request data.")

        elif status_code == 429:
            st.warning("Too many requests. Try again later.")

        elif status_code == 500:
            st.warning(
                "Backend internal error. Check Render logs."
            )

        elif status_code in (502, 503, 504):
            st.warning(
                "Backend unavailable or restarting. "
                "Please try again."
            )

    elif isinstance(error, requests.exceptions.Timeout):
        st.error("Backend request timed out.")

    elif isinstance(error, requests.exceptions.ConnectionError):
        st.error("Backend connection failed.")

    else:
        st.error("Unexpected request error.")


# Application Header
st.title("🤖 AI Customer Support Assistant")

st.caption(
    "FastAPI • Gemini • RAG • SQLite | Ankit Gupta"
)

st.info(
    "Portfolio demonstration. "
    "Please use fictional customer information."
)

if not API_KEY:
    st.error("Backend API key is not configured.")
    st.stop()


# Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False


# Sidebar
with st.sidebar:

    st.header("Customer Information")

    name = st.text_input(
        "Customer name",
        "Demo Customer",
        max_chars=100
    )

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.header("System Status")

    try:
        response = requests.get(
            API + "/health",
            timeout=30
        )

        if response.ok:
            st.success("Backend Online")
        else:
            st.error(
                f"Backend Error: {response.status_code}"
            )

    except requests.exceptions.Timeout:
        st.warning("Backend health check timed out.")

    except requests.RequestException:
        st.warning("Backend unavailable")


# Application Tabs
chat, admin = st.tabs([
    "💬 Customer Chat",
    "🔐 Admin Dashboard"
])


# Customer Chat
with chat:

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    if question := st.chat_input(
        "How can we help?",
        max_chars=2000
    ):

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner("Processing your request..."):

                try:
                    response = requests.post(
                        API + "/chat",
                        headers=HEADERS,
                        json={
                            "name": name,
                            "question": question
                        },
                        timeout=180
                    )

                    response.raise_for_status()

                    data = response.json()

                    answer = data["answer"]

                    if data["ticket_created"]:

                        answer += (
                            f"\n\nTicket #{data['ticket_id']}"
                            f" created."
                            f"\nPriority: {data['priority']}"
                        )

                    st.write(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                    with st.expander("Retrieved Sources"):
                        st.json(data.get("sources", []))

                except requests.RequestException as e:
                    show_api_error(e)

                except (KeyError, ValueError, TypeError):
                    st.error("Invalid response from backend.")


# Admin Dashboard
with admin:

    st.header("Support Ticket Dashboard")

    if not st.session_state.admin_logged_in:

        st.warning("Admin authentication required.")

        password = st.text_input(
            "Admin Password",
            type="password"
        )

        if st.button("Admin Login"):

            if ADMIN_PASSWORD and secrets.compare_digest(
                password.encode("utf-8"),
                ADMIN_PASSWORD.encode("utf-8")
            ):

                st.session_state.admin_logged_in = True
                st.rerun()

            else:
                st.error("Invalid admin password.")

    else:

        st.success("Admin authenticated")

        if st.button("Logout"):

            st.session_state.admin_logged_in = False
            st.rerun()

        try:

            response = requests.get(
                API + "/tickets",
                headers=HEADERS,
                timeout=30
            )

            response.raise_for_status()

            tickets = response.json()

            a, b, c, d = st.columns(4)

            a.metric("Total Tickets", len(tickets))

            b.metric(
                "Open",
                sum(
                    t["status"] == "Open"
                    for t in tickets
                )
            )

            c.metric(
                "High Priority",
                sum(
                    t["priority"] == "High"
                    for t in tickets
                )
            )

            d.metric(
                "Resolved",
                sum(
                    t["status"] == "Resolved"
                    for t in tickets
                )
            )

            st.dataframe(
                tickets,
                use_container_width=True
            )

            if tickets:

                ticket_id = st.selectbox(
                    "Select Ticket ID",
                    [t["id"] for t in tickets]
                )

                status = st.selectbox(
                    "Update Status",
                    ["Open", "Pending", "Resolved"]
                )

                if st.button("Update Ticket"):

                    response = requests.patch(
                        f"{API}/tickets/{ticket_id}",
                        headers=HEADERS,
                        json={"status": status},
                        timeout=30
                    )

                    response.raise_for_status()
                    st.rerun()

        except requests.RequestException as e:
            show_api_error(e)

        except (KeyError, ValueError, TypeError):
            st.error("Invalid ticket data from backend.")
