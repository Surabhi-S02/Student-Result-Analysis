import streamlit as st
import pandas as pd
from streamlit_option_menu import option_menu

# page configuration
st.set_page_config(page_title="Student result Analysis", layout="wide")
st.title("Student Result Analysis")

with st.sidebar:

    st.header("Upload dataset")
    uploaded_file=st.file_uploader("Upload CSV file", type=["csv"])

    st.markdown("---")

    selected=option_menu(
        menu_title="Menu",  
        options=[
            "Raw Data",
            "Student Results",
            "Topper",
            "Search Student",
            "Subject Analysis",
            "Total Marks",
            "Pass/Fail Analysis",
            "Pivot Table",
            ],
        icons=[
            "table",
            "bar-chart",
            "trophy",
            "search",
            "book",
            "calculator",
            "check-circle",
            "grid"
        ],
        menu_icon="Menu-button-wide",
        default_index=0
    )

# Check uploaded file
if uploaded_file is None:
        st.warning("Please upload a csv file to continue...")
        st.stop()

df=pd.read_csv(uploaded_file)

# Subject columns in your dataset
subject_columns = [
    col for col in df.columns
    if col.endswith("_Marks")
    and col != "Total_Marks"
]

number_of_subjects = len(subject_columns)

st.metric("Number of Subjects", number_of_subjects)

# RAW DATA
if selected=="Raw Data":
    st.subheader("Raw Data")
    st.dataframe(df)

# STUDENT RESULTS
elif selected=="Student Results":
    total=df.groupby("Student_Name")["Total_Marks"].sum()
    avg=df.groupby("Student_Name")["Percentage"].mean()

    result=pd.DataFrame({
          "Total": total,
          "Average Percentage": avg
    }).reset_index()
    st.subheader("Student Results")
    st.dataframe(result)

# TOPPER
elif selected=="Topper":
     total=df.groupby("Student_Name")["Total_Marks"].sum().sort_values(ascending=False)

     n=st.number_input(
          "How many toppers do you want? ", 
          min_value=1, 
          max_value=len(total), 
          value=1)

     st.subheader(f"Top {n} Students")
     st.dataframe(total.head(n))

# SEARCH STUDENT
elif selected=="Search Student":
     st.subheader("Search Student")

     search_name=st.text_input("Enter Student Name")

     if search_name:
          filtered_df=df[df["Student_Name"].str.lower()==search_name.strip().lower()]

          if not filtered_df.empty:
               st.success(f"Showing results for {search_name}")
               st.dataframe(filtered_df)

               total=filtered_df["Total_Marks"].sum()
               percentage=filtered_df["Percentage"].mean()

               st.write(f"Total Marks: {total}")
               st.write(f"Percentage: {percentage:.2f}%")

          else:
               st.error("Student not found.")


# SUBJECT ANALYSIS
elif selected=="Subject Analysis":
     
     st.subheader("Subject Analysis")
     subject_avg=df[subject_columns].mean()
     subject_avg=subject_avg.reset_index()
     subject_avg.columns=["Subject", "Average Marks"]
     
     st.dataframe(subject_avg)
     st.bar_chart(subject_avg.set_index("Subject"))

# TOTAL MARKS 
elif selected=="Total Marks":
     st.subheader("Total Marks Analysis")
     total=df.groupby("Student_Name")["Total_Marks"].sum()

     st.dataframe(total.reset_index())
     st.metric(
          "Class Total Marks",
          int(df["Total_Marks"].sum())
     )

     st.metric(
          "Class Average Marks",
          round(df["Total_Marks"].mean(), 2)
     )
     

# PASS/FAIL ANALYSIS
elif selected == "Pass/Fail Analysis":

    pass_marks = st.slider(
        "Select passing marks",
        min_value=0,
        max_value=300,
        value=75
    )

    # Calculate Pass or Fail
    df["Result"] = df["Total_Marks"].apply(
        lambda x: "Pass" if x >= pass_marks else "Fail"
    )

    st.subheader("Summary")
    result_count=df["Result"].value_counts()

    #Always display both Pass and Fail
    summary = result_count.reindex(["Pass", "Fail"], fill_value=0)

    st.dataframe(
    summary.rename_axis("Result").reset_index(name="Count"),
    hide_index=True
    )

    st.subheader("Result Analysis")

    # Display Student Name, Total Marks and Result
    st.dataframe(
        df[["Student_Name", "Total_Marks", "Percentage", "Result"]]
    )


# PIVOT TABLE
elif selected=="Pivot Table":
     st.subheader("Student vs Subject")
     
     # convert subject into rows
     melted_df=df.melt(
          id_vars=["Student_Name"],
          value_vars=subject_columns,
          var_name="Subject",
          value_name="Marks"
     )

     pivot=melted_df.pivot_table(
          values="Marks",
          index="Student_Name",
          columns="Subject",
          aggfunc="sum"
     )

     st.dataframe(pivot)
