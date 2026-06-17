import streamlit as st
from datetime import datetime
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8000"

st.title("Expense Management System")

tab1, tab2 = st.tabs(["Add/Update", "Analytics"])

# =========================
# Add / Update Expenses Tab
# =========================
with tab1:

    selected_date = st.date_input(
        "Enter Date",
        datetime(2026, 6, 11),
        label_visibility="collapsed"
    )

    response = requests.get(
        f"{API_URL}/expenses/{selected_date}"
    )

    if response.status_code == 200:
        existing_expenses = response.json()
    else:
        st.error("Failed to retrieve expenses")
        existing_expenses = []

    categories = [
        "Rent",
        "Food",
        "Shopping",
        "Entertainment",
        "Others"
    ]

    expenses = []

    with st.form(key="expense_form"):

        for i in range(5):

            if i < len(existing_expenses):
                amount = existing_expenses[i]["amount"]
                category = existing_expenses[i]["category"]
                notes = existing_expenses[i]["notes"]
            else:
                amount = 0.0
                category = "Shopping"
                notes = ""

            category_index = (
                categories.index(category)
                if category in categories
                else 0
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                amount_input = st.number_input(
                    "Amount",
                    min_value=0.0,
                    step=1.0,
                    value=float(amount),
                    key=f"amount_{i}",
                    label_visibility="collapsed"
                )

            with col2:
                category_input = st.selectbox(
                    "Category",
                    options=categories,
                    index=category_index,
                    key=f"category_{i}",
                    label_visibility="collapsed"
                )

            with col3:
                notes_input = st.text_input(
                    "Notes",
                    value=notes,
                    key=f"notes_{i}",
                    label_visibility="collapsed"
                )

            expenses.append({
                "amount": amount_input,
                "category": category_input,
                "notes": notes_input
            })

        submit_button = st.form_submit_button(
            "Save Expenses"
        )

        if submit_button:

            filtered_expenses = [
                expense
                for expense in expenses
                if expense["amount"] > 0
            ]

            if not filtered_expenses:
                st.warning("Please enter at least one expense.")
            else:
                save_response = requests.post(
                    f"{API_URL}/expenses/{selected_date}",
                    json=filtered_expenses
                )

                if save_response.status_code == 200:
                    st.success("Expenses saved successfully!")
                else:
                    st.error(
                        f"Failed to save expenses: {save_response.text}"
                    )

# =========================
# Analytics Tab
# =========================
with tab2:

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start Date",
            datetime(2024, 8, 1),
            key="start_date"
        )

    with col2:
        end_date = st.date_input(
            "End Date",
            datetime(2024, 8, 5),
            key="end_date"
        )

    if st.button("Get Analytics"):

        payload = {
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d")
        }

        response = requests.post(
            f"{API_URL}/analytics/",
            json=payload
        )

        if response.status_code == 200:

            analytics_data = response.json()

            data = {
                "Category": list(analytics_data.keys()),
                "Total": [
                    analytics_data[category]["total"]
                    for category in analytics_data
                ],
                "Percentage": [
                    analytics_data[category]["percentage"]
                    for category in analytics_data
                ]
            }

            df = pd.DataFrame(data)

            df_sorted = df.sort_values(
                by="Percentage",
                ascending=False
            )

            st.subheader(
                "Expense Breakdown By Category"
            )

            st.bar_chart(
                data=df_sorted.set_index("Category")[
                    "Percentage"
                ],
                use_container_width=True
            )

            df_sorted["Total"] = df_sorted[
                "Total"
            ].map("{:.2f}".format)

            df_sorted["Percentage"] = df_sorted[
                "Percentage"
            ].map("{:.2f}".format)

            st.table(df_sorted)

        else:
            st.error("Failed to fetch analytics.")