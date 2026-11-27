
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime

from src.ticket_classifier import classify_ticket


# ---------------------------------------
# 1. PROJECT CONFIGURATION
# ---------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = PROJECT_DIR / "data" / "crm_output.csv"

COLUMNS = [
    "ticket_id",
    "customer_name",
    "issue",
    "category",
    "priority",
    "status",
    "suggested_reply"
]

st.set_page_config(
    page_title="AI Ticket Triage CRM",
    page_icon="🎫",
    layout="wide"
)


# ---------------------------------------
# 2. LOAD CRM DATA
# ---------------------------------------

def load_data():

    if OUTPUT_FILE.exists():
        try:
            df = pd.read_csv(OUTPUT_FILE)
            return df.reindex(columns=COLUMNS)
        except Exception:
            st.error("Unable to read CRM output file.")
            return pd.DataFrame(columns=COLUMNS)

    return pd.DataFrame(columns=COLUMNS)


# ---------------------------------------
# 3. SAVE NEW TICKET
# ---------------------------------------

def save_ticket(record):

    df = load_data()

    new_row = pd.DataFrame([record], columns=COLUMNS)

    df = pd.concat([df, new_row], ignore_index=True)

    df.to_csv(OUTPUT_FILE, index=False)


# ---------------------------------------
# 4. GENERATE NEW TICKET ID
# ---------------------------------------

def generate_ticket_id():

    df = load_data()

    if df.empty:
        return "T001"

    numbers = []

    for ticket_id in df["ticket_id"].dropna():

        try:
            numbers.append(int(str(ticket_id)[1:]))
        except ValueError:
            continue

    next_number = max(numbers, default=0) + 1

    return f"T{next_number:03d}"


# ---------------------------------------
# 5. DASHBOARD HEADER
# ---------------------------------------

st.title("🎫 AI Ticket Triage Mini CRM")

st.markdown(
    "### Intelligent Customer Support Ticket Classification"
)

st.caption(
    "Powered by Google Gemini AI | Python | Streamlit"
)

st.divider()


# ---------------------------------------
# 6. SIDEBAR NAVIGATION
# ---------------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a section",
    [
        "Dashboard",
        "New Ticket Classification",
        "Ticket Management"
    ]
)


# Load latest CRM records
df = load_data()


# ---------------------------------------
# 7. DASHBOARD OVERVIEW
# ---------------------------------------

if page == "Dashboard":

    st.subheader("Dashboard Overview")

    total = len(df)

    open_tickets = (
        df["status"] == "open"
    ).sum()

    high_priority = (
        df["priority"] == "high"
    ).sum()

    clarification = (
        df["status"] == "needs clarification"
    ).sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tickets", total)
    col2.metric("Open Tickets", int(open_tickets))
    col3.metric("High Priority", int(high_priority))
    col4.metric("Needs Clarification", int(clarification))

    st.divider()

    if not df.empty:

        left, right = st.columns(2)

        with left:

            st.subheader("Category Analysis")

            category_counts = (
                df["category"]
                .value_counts()
            )

            st.bar_chart(category_counts)

        with right:

            st.subheader("Priority Analysis")

            priority_counts = (
                df["priority"]
                .value_counts()
                .reindex(
                    ["high", "medium", "low"],
                    fill_value=0
                )
            )

            st.bar_chart(priority_counts)

        st.divider()

        st.subheader("Recent Customer Tickets")

        st.dataframe(
            df.tail(10).iloc[::-1],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No customer tickets are available yet.")


# ---------------------------------------
# 8. NEW TICKET CLASSIFICATION
# ---------------------------------------

elif page == "New Ticket Classification":

    st.subheader("Classify a New Customer Ticket")

    with st.form("ticket_form"):

        customer_name = st.text_input(
            "Customer Name"
        )

        issue = st.text_area(
            "Describe the Customer Issue",
            placeholder="Example: My GPS tracker is not sending location data."
        )

        submitted = st.form_submit_button(
            "Classify Ticket Using AI"
        )

    if submitted:

        if not customer_name.strip() or not issue.strip():

            st.warning(
                "Please enter both customer name and issue."
            )

        else:

            with st.spinner(
                "Gemini AI is analyzing the customer complaint..."
            ):

                try:

                    result = classify_ticket(issue.strip())

                    ticket_id = generate_ticket_id()

                    record = {
                        "ticket_id": ticket_id,
                        "customer_name": customer_name.strip(),
                        "issue": issue.strip(),
                        "category": result["category"],
                        "priority": result["priority"],
                        "status": result["status"],
                        "suggested_reply": result["suggested_reply"]
                    }

                    save_ticket(record)

                    st.success(
                        "Ticket classified and saved successfully!"
                    )

                    st.subheader("Classification Results")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Ticket ID",
                        ticket_id
                    )

                    col2.metric(
                        "Category",
                        result["category"].title()
                    )

                    col3.metric(
                        "Priority",
                        result["priority"].upper()
                    )

                    st.write(
                        "**Ticket Status:**",
                        result["status"].title()
                    )

                    st.subheader("AI Suggested Reply")

                    st.info(result["suggested_reply"])

                except Exception as error:

                    st.error(
                        f"Classification failed: {error}"
                    )


# ---------------------------------------
# 9. TICKET MANAGEMENT
# ---------------------------------------

elif page == "Ticket Management":

    st.subheader("Customer Ticket Management")

    df = load_data()

    if not df.empty:

        search = st.text_input(
            "Search by Ticket ID or Customer Name"
        )

        if search:

            filtered_df = df[
                df["ticket_id"].astype(str).str.contains(
                    search, case=False, na=False
                )
                |
                df["customer_name"].astype(str).str.contains(
                    search, case=False, na=False
                )
            ]

        else:

            filtered_df = df

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("View Individual Ticket")

        selected_ticket = st.selectbox(
            "Select Ticket ID",
            df["ticket_id"].astype(str).tolist()
        )

        ticket = df[
            df["ticket_id"].astype(str) == selected_ticket
        ].iloc[-1]

        st.write("**Customer:**", ticket["customer_name"])

        st.write("**Issue:**", ticket["issue"])

        st.write("**Category:**", ticket["category"])

        st.write("**Priority:**", ticket["priority"])

        st.write("**Status:**", ticket["status"])

        st.write("**Suggested Reply:**")

        st.info(ticket["suggested_reply"])

    else:

        st.info("No tickets available. Please classify a new ticket.")
