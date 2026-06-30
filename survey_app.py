'''
The Survey Analysis Tool is an interactive web application built using Streamlit that allows users to analyze and visualize survey data with ease. The core objective of this project is to help stakeholders explore responses by filtering them based on two key fields: "Are you a:" (e.g., role of respondent) and "Department of the Student :".

Once filters are applied, users can:

1. Select any survey question to analyze its response distribution

2. Optionally filter by specific answers within that question

3. Visualize the results using interactive charts (e.g., bar graphs)

4. This tool simplifies the process of extracting insights from large survey datasets and is designed to be lightweight, user-friendly, and adaptable for academic or institutional use.

5.View the filtered responses in tabular format
'''


# === Imports ===
import streamlit as st                 # For the interactive web app interface
import pandas as pd                   # For data manipulation and filtering
import plotly.express as px           # For creating interactive charts

# === Streamlit Page Configuration ===
# Sets the page title and layout width
st.set_page_config(page_title="Survey Analysis Tool", layout="wide")

# === App Title and Introduction ===
st.markdown("""
# 📊 Survey Analysis Tool  
Easily filter, explore, and visualize survey responses based on role and department.
""")

# === File Upload Section ===
st.markdown("### 📁 Upload Survey CSV")
uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])  # Accept only .csv files

# === Main Logic Starts After File Upload ===
if uploaded_file:
    # Load CSV into DataFrame
    df = pd.read_csv(uploaded_file)

    # Define the required columns we need for filtering
    required_cols = ["Are you a:", "Department of the Student :"]
   

    # Check if required columns exist in the uploaded data
    if all(col in df.columns for col in required_cols):

        # === Sidebar Filters ===
        st.sidebar.header("🔍 Filter Responses")

        # Dropdown to select role (e.g., Undergraduate, Graduate)
        role = st.sidebar.selectbox("👤 Select Role", sorted(df["Are you a:"].dropna().unique()))

        # Dropdown to select department
        dept = st.sidebar.selectbox("🏛️ Select Department", sorted(df["Department of the Student :"].dropna().unique()))

        # Apply filters to DataFrame
        filtered_df = df[
            (df["Are you a:"].astype(str) == str(role)) &
            (df["Department of the Student :"].astype(str) == str(dept))
        ]

        # === Display Filtered Response Count ===
        st.markdown(f"### 🎯 Showing **{len(filtered_df)}** filtered responses")

        # Collapsible section to show filtered raw data
        with st.expander("📋 View Raw Filtered Data"):
            st.dataframe(filtered_df, use_container_width=True)

        # === Survey Question Analysis Section ===
        st.markdown("---")
        st.markdown("### 📌 Select a Question to Analyze")

        # Get all columns except the filter columns
        question_cols = [col for col in df.columns if col not in required_cols]

        # Dropdown to select a specific survey question
        selected_question = st.selectbox("📝 Survey Question", question_cols)

        # Proceed only if a valid question is selected
        if selected_question:
            st.markdown(f"#### 📈 Distribution for: *{selected_question}*")

            # Get unique answers to the selected question
            unique_answers = filtered_df[selected_question].dropna().unique()

            # Optional checkbox to enable specific answer filtering
            apply_filter = False
            selected_answers = []

            if len(unique_answers) > 1:
                apply_filter = st.checkbox("🔍 Filter specific answers?")
                if apply_filter:
                    # Multiselect box to pick one or more answers
                    selected_answers = st.multiselect("Select answer(s)", sorted(unique_answers))

            # Create a copy of the filtered dataset for final display
            final_df = filtered_df.copy()

            # Apply answer filter if selected
            if apply_filter and selected_answers:
                final_df = final_df[final_df[selected_question].isin(selected_answers)]

            # === Layout Columns for Data and Chart ===
            col1, col2 = st.columns([2, 3])

            # Left: Show value counts of the selected question
            with col1:
                st.dataframe(final_df[[selected_question]].value_counts().reset_index(name="Count"))

            # Right: Display chart using Plotly
            with col2:
                chart = px.histogram(
                    final_df,
                    x=selected_question,
                    color=selected_question,
                    title="Response Distribution",
                    text_auto=True  # Show count values on bars
                )
                st.plotly_chart(chart, use_container_width=True)

    else:
        # If required columns are missing, show error
        st.error(f"❌ Your CSV must include the following columns: {required_cols}")

else:
    # Prompt user to upload file if none provided yet
    st.info("👆 Please upload a CSV file to begin.")
