AI Coding – Project Timesheet Status Reporter

1. Objective

To develop a Timesheet Status Reporter application using Python and Streamlit with the help of AI coding assistance.

2. AI Coding Prompt

Create a Python Streamlit application that allows users to upload a CSV file, validate the data, calculate project-wise working hours, and generate an AI-based summary report.

3. Code Used

import streamlit as st
import pandas as pd

uploaded_file = st.file_uploader(
    "Choose your timesheets.csv file",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.dataframe(df)

4. Bug Found

During development, the application showed errors when the uploaded CSV file had missing required columns.

5. How the Bug Was Fixed

Added column validation before processing the uploaded CSV file. The application now checks whether all required columns are present and displays an error message if any column is missing.

6. Testing

- Tested valid CSV upload.
- Tested missing columns.
- Tested empty required fields.
- Tested invalid date and numeric values.
- Tested duplicate records.
- Verified successful CSV upload.

7. Result

The application successfully processes valid timesheet data and displays project information and AI-generated reports.

8. Learning Outcome

I learned Python, Streamlit, Pandas, CSV validation, debugging, AI integration, and basic application development.
