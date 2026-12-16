import streamlit as st
from groq import Groq
import pandas as pd
import json
import os
client = Groq(
    api_key=st.secrets["GROQ_API_KEY"]
)

st.set_page_config(
    page_title="Time Sheet Status Reporter",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Time Sheet Status Reporter")
st.write("Upload and analyse project timesheets.")

# Required CSV columns
REQUIRED_COLUMNS = [
    "entry_id",
    "employee",
    "project",
    "task",
    "date",
    "hours",
    "budget_hours"
]

# CSV upload section
st.header("1. Upload Timesheet CSV")

uploaded_file = st.file_uploader(
    "Choose your timesheets.csv file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        df = pd.read_csv(uploaded_file)

        if df.empty:
            st.error("The uploaded CSV file is empty.")
            st.stop()

        # Check required columns
        missing_columns = [
            col for col in REQUIRED_COLUMNS
            if col not in df.columns
        ]

        if missing_columns:
            st.error(f"Missing columns: {missing_columns}")
            st.stop()

        # Check empty values
        if df[REQUIRED_COLUMNS].isnull().any().any():
            st.error("Some required fields are empty.")
            st.stop()

        # Convert data types
        df["hours"] = pd.to_numeric(
            df["hours"], errors="coerce"
        )

        df["budget_hours"] = pd.to_numeric(
            df["budget_hours"], errors="coerce"
        )

        df["date"] = pd.to_datetime(
            df["date"], errors="coerce"
        )

        if df[["hours", "budget_hours", "date"]].isnull().any().any():
            st.error("Invalid date or numeric values found.")
            st.stop()

        if (df["hours"] <= 0).any():
            st.error("Hours must be greater than zero.")
            st.stop()

        if (df["budget_hours"] < 0).any():
            st.error("Budget hours cannot be negative.")
            st.stop()

        if (df["budget_hours"] == 0).any():
            st.warning("Some projects have zero budget. They need special handling.")

        st.success("CSV uploaded and validated successfully!")

        # Display record count
        st.header("2. Uploaded Timesheet Preview")

        st.metric("Total Records", len(df))

        st.dataframe(
            df,
            use_container_width=True,
            height=400
        )

        st.write("CSV column names:")
        st.write(list(df.columns))
        # Project-wise total hours calculation
        st.header("3. Project-wise Total Hours")

        project_hours = df.groupby("project")["hours"].sum().reset_index()

        project_hours.columns = ["Project", "Total Hours"]

        st.dataframe(project_hours, use_container_width=True)

        # Budget used percentage calculation
        st.header("4. Project Budget Usage")

        project_budget = df.groupby("project").agg(
            Total_Hours=("hours", "sum"),
            Budget_Hours=("budget_hours", "max")
        ).reset_index()

        project_budget["Budget_Used_Percentage"] = (
            project_budget["Total_Hours"] /
            project_budget["Budget_Hours"] * 100
        ).round(2)

        st.dataframe(project_budget, use_container_width=True)

        # Red, Amber, Green Project Status
        st.header("5. Project Risk Status")

        def get_project_status(percentage):
            if percentage > 100:
                return "RED - Budget Exceeded"
            elif percentage >= 80:
                return "AMBER - Near Budget Limit"
            else:
                return "GREEN - Normal"

        project_budget["Project_Status"] = (
            project_budget["Budget_Used_Percentage"]
            .apply(get_project_status)
        )

        st.dataframe(project_budget, use_container_width=True)
        # Detect entries above 12 hours
        st.header("5. Entries Above 12 Hours")

        overtime_entries = df[df["hours"] > 12]

        st.metric("Entries Above 12 Hours", len(overtime_entries))

        if not overtime_entries.empty:
            st.dataframe(overtime_entries, use_container_width=True)
        else:
            st.success("No entries above 12 hours found.")

            # Project effort charts
        st.header("6. Project Effort Charts")

        st.subheader("Total Hours by Project")

        st.bar_chart(
            project_hours.set_index("Project")
        )

        st.subheader("Budget Used by Project")

        st.bar_chart(
            project_budget.set_index("project")[
                ["Budget_Used_Percentage"]
            ]
        )

    except pd.errors.EmptyDataError:
        st.error("The uploaded CSV contains no data.")

    except Exception as e:
        st.error(f"Unable to read CSV: {e}")

else:
    st.info("Please upload your timesheets.csv file to continue.")

    # Display existing dashboard
    DATA_FILE = "data/dataset.json"

    if os.path.exists(DATA_FILE):

        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        old_df = pd.DataFrame(data)

        st.header("Existing Timesheet Dashboard")

        col1, col2, col3, col4, col5 = st.columns(5)

        col1.metric("Total Records", len(old_df))
        col2.metric("Submitted", len(old_df[old_df["status"] == "Submitted"]))
        col3.metric("Pending", len(old_df[old_df["status"] == "Pending"]))
        col4.metric("Approved", len(old_df[old_df["status"] == "Approved"]))
        col5.metric("Rejected", len(old_df[old_df["status"] == "Rejected"]))

        st.subheader("Search and Filter Timesheets")

        search = st.text_input("Search Employee Name")

        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Submitted", "Pending", "Approved", "Rejected"]
        )

        filtered_df = old_df.copy()

        if search:
            filtered_df = filtered_df[
                filtered_df["employee_name"].str.contains(
                    search, case=False, na=False
                )
            ]

        if status_filter != "All":
            filtered_df = filtered_df[
                filtered_df["status"] == status_filter
            ]
        st.write(f"Showing {len(filtered_df)} records")

        st.dataframe(filtered_df, use_container_width=True)

# Weekly Status Email Generator
st.header("📧 Weekly Project Status Email")

if st.button("Generate Weekly Status Email"):

    try:
        if uploaded_file is not None:
            email_df = df
        else:
            email_df = pd.DataFrame(data)

        total_records = len(email_df)

        email_content = f"""
Subject: Weekly Timesheet Status Report

Hello Team,

Please find the weekly timesheet summary below.

Total Timesheet Records: {total_records}
"""

        if "status" in email_df.columns:
            email_content += "\nTimesheet Status Summary:\n"
            email_content += email_df["status"].value_counts().to_string()

        if "hours" in email_df.columns:
            email_content += "\n\nTotal Hours Worked: "
            email_content += str(email_df["hours"].sum())

        if "project" in email_df.columns:
            email_content += "\n\nProject Summary:\n"
            email_content += email_df.groupby("project").size().to_string()

        email_content += """

Please review the above information.

Regards,
Timesheet Management System
"""

        st.success("Weekly Status Email Generated!")
        st.text_area(
            "Email Preview",
            email_content,
            height=350
        )

        st.download_button(
            "Download Email",
            email_content,
            file_name="weekly_status_report.txt",
            mime="text/plain"
        )

    except Exception as e:
        st.error(f"Unable to generate email: {e}")
st.caption("Project Timesheet Status Reporter - AI-59")
st.subheader("🤖 Groq AI Connection Test")

if st.button("Test Groq Connection"):
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "user", "content": "Say Hello"}
            ]
        )

        st.success("Groq AI Connected Successfully!")
        st.write(response.choices[0].message.content)

    except Exception as e:
        st.error(f"Connection failed: {e}")

        # AI Report Generation
st.subheader("🤖 AI Timesheet Report")

if st.button("Generate AI Report"):

    try:
        # Get timesheet data
        if uploaded_file is not None:
            report_df = df
        else:
            with open("data/dataset.json", "r", encoding="utf-8") as file:
                report_data = json.load(file)

            report_df = pd.DataFrame(report_data)

        # Prepare data summary
        summary = f"""
        Total Records: {len(report_df)}
        Available Columns: {list(report_df.columns)}
        """

        if "status" in report_df.columns:
            summary += "\nStatus Summary:\n"
            summary += report_df["status"].value_counts().to_string()

        if "hours" in report_df.columns:
            summary += "\nHours Summary:\n"
            summary += report_df["hours"].describe().to_string()

        if "project" in report_df.columns:
            summary += "\nProject Summary:\n"
            summary += report_df.groupby("project").size().to_string()

        # Generate AI report
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": "You are a timesheet analysis assistant. Explain the results in simple English. Identify important observations and suggestions."
                },
                {
                    "role": "user",
                    "content": f"Analyse this timesheet data and prepare a report:\n{summary}"
                }
            ]
        )

        st.success("AI Report Generated Successfully!")
        st.write(response.choices[0].message.content)

    except Exception as e:
        st.error(f"Unable to generate AI report: {e}")