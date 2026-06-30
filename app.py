'''
The Survey Analysis Tool is an interactive web application built using Streamlit
that allows users to analyze and visualize survey data with ease.

The tool lets users:

1. Upload a survey CSV file.
2. Filter responses based on respondent role.
3. Select any survey question.
4. View the distribution of responses.
5. Optionally filter by specific answers.
6. Display the filtered data and visualize it using charts.
'''

# ==============================
# Imports
# ==============================

import streamlit as st
import pandas as pd
import plotly.express as px

# ==============================
# Streamlit Page Configuration
# ==============================

st.set_page_config(
    page_title="Survey Analysis Tool",
    layout="wide"
)

# ==============================
# App Title
# ==============================

st.title("📊 Survey Analysis Tool")
st.write("Easily filter, explore, and visualize survey responses.")

# ==============================
# File Upload
# ==============================

uploaded_file = st.file_uploader(
    "📁 Upload Survey CSV",
    type=["csv"]
)

# ==============================
# Main Program
# ==============================

if uploaded_file is not None:

    # Read CSV
    df = pd.read_csv(uploaded_file)

    # Remove extra spaces from column names
    df.columns = df.columns.str.strip()

    # ==============================
    # Debug Information
    # ==============================

    st.subheader("📋 CSV Information")

    st.write("Columns in CSV:")
    st.write(df.columns.tolist())

    st.write("First 5 Rows:")
    st.dataframe(df.head())

    # ==============================
    # Required Column
    # ==============================

    required_cols = ["Are you a:"]

    if all(col in df.columns for col in required_cols):

        # Remove spaces from role values
        df["Are you a:"] = df["Are you a:"].astype(str).str.strip()

        # Display unique roles
        st.write("Unique Roles:")
        st.write(df["Are you a:"].unique())

        # ==============================
        # Sidebar
        # ==============================

        st.sidebar.header("🔍 Filter Responses")

        role = st.sidebar.selectbox(
            "👤 Select Role",
            sorted(df["Are you a:"].dropna().unique())
        )

        # Filter dataframe
        filtered_df = df[
            df["Are you a:"] == role
        ]

        # ==============================
        # Show Filtered Count
        # ==============================

        st.markdown(f"### 🎯 Showing **{len(filtered_df)}** responses")

        # Raw Data
        with st.expander("📋 View Filtered Data"):
            st.dataframe(filtered_df, use_container_width=True)

        # ==============================
        # Select Question
        # ==============================

        question_cols = [
            col for col in df.columns
            if col not in required_cols
        ]

        selected_question = st.selectbox(
            "📝 Survey Question",
            question_cols
        )

        # ==============================
        # Analyze Question
        # ==============================

        if selected_question:

            st.subheader(
                f"📈 Distribution for: {selected_question}"
            )

            unique_answers = (
                filtered_df[selected_question]
                .dropna()
                .unique()
            )

            apply_filter = False
            selected_answers = []

            if len(unique_answers) > 1:

                apply_filter = st.checkbox(
                    "🔍 Filter specific answers"
                )

                if apply_filter:

                    selected_answers = st.multiselect(
                        "Select answer(s)",
                        sorted(unique_answers)
                    )

            # Final dataframe

            final_df = filtered_df.copy()

            if apply_filter and selected_answers:

                final_df = final_df[
                    final_df[selected_question].isin(selected_answers)
                ]

            # ==============================
            # Table + Chart
            # ==============================

            col1, col2 = st.columns([2, 3])

            with col1:

                counts = (
                    final_df[selected_question]
                    .value_counts()
                    .reset_index()
                )

                counts.columns = [selected_question, "Count"]

                st.dataframe(
                    counts,
                    use_container_width=True
                )

            with col2:

                chart = px.histogram(
                    final_df,
                    x=selected_question,
                    color=selected_question,
                    title="Response Distribution",
                    text_auto=True
                )

                st.plotly_chart(
                    chart,
                    use_container_width=True
                )

    else:

        st.error(
            f"❌ Required column not found: {required_cols}"
        )

else:

    st.info("👆 Please upload a CSV file to begin.")