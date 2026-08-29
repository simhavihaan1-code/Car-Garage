import io
from github import Github
import pandas as pd
import streamlit as st

st.title("🏎️ Personal Garage & Spec Comparison")

# GitHub configuration from Secrets
GITHUB_TOKEN = st.secrets["GITHUB_TOKEN"]
REPO_NAME = st.secrets["REPO_NAME"]
FILE_PATH = "my_garage_db.csv"


def get_data_from_github():
  g = Github(GITHUB_TOKEN)
  repo = g.get_repo(REPO_NAME)
  try:
    file_content = repo.get_contents(FILE_PATH)
    csv_data = file_content.decoded_content.decode("utf-8")
    df = pd.read_csv(io.StringIO(csv_data))
    return df, file_content.sha
  except Exception:
    df = pd.DataFrame(
        columns=["Car Name", "Horsepower", "Torque (Nm)", "0-100 km/h", "Price"]
    )
    return df, None


def save_data_to_github(df, commit_message):
  g = Github(GITHUB_TOKEN)
  repo = g.get_repo(REPO_NAME)
  csv_buffer = io.StringIO()
  df.to_csv(csv_buffer, index=False)
  new_content = csv_buffer.getvalue()

  try:
    file_content = repo.get_contents(FILE_PATH)
    repo.update_file(
        FILE_PATH, commit_message, new_content, file_content.sha
    )
  except Exception:
    repo.create_file(FILE_PATH, commit_message, new_content)


df, sha = get_data_from_github()

menu = st.sidebar.selectbox(
    "Navigation",
    ["Add New Car", "Compare Cars", "View Full Database", "Delete Car"],
)

# 1. ADD NEW CAR
if menu == "Add New Car":
  st.subheader("Add Vehicle Specifications")
  with st.form("car_form"):
    name = st.text_input("Car Make & Model (e.g. BMW M4)")
    hp = st.number_input("Horsepower (BHP)", min_value=0.0, step=1.0)
    torque = st.number_input("Torque (Nm)", min_value=0.0, step=1.0)
    zero_hundred = st.number_input(
        "0-100 km/h Time (sec)", min_value=0.0, step=0.1, format="%.2f"
    )
    price = st.text_input(
        "Price (e.g., ₹ 1.55 Crore, $79,100, or 5.53 Lakh)", value=""
    )

    submitted = st.form_submit_button("Save to Garage")
    if submitted and name:
      new_car = pd.DataFrame([{
          "Car Name": name,
          "Horsepower": hp,
          "Torque (Nm)": torque,
          "0-100 km/h": zero_hundred,
          "Price": price,
      }])

      updated_df = pd.concat([df, new_car], ignore_index=True)
      save_data_to_github(updated_df, f"Add car: {name}")
      st.success(f"{name} saved permanently to your garage!")
      st.rerun()

# 2. COMPARE CARS
elif menu == "Compare Cars":
  st.subheader("Side-by-Side Head-to-Head")
  if not df.empty and "Car Name" in df.columns:
    selected_cars = st.multiselect(
        "Select vehicles to compare:",
        df["Car Name"].dropna().unique(),
        default=list(df["Car Name"].dropna().unique()[:2]),
    )

    if selected_cars:
      comparison_df = df[df["Car Name"].isin(selected_cars)]
      st.dataframe(comparison_df.set_index("Car Name").T)
  else:
    st.info("Your garage is empty. Add some cars first!")

# 3. VIEW DATABASE
elif menu == "View Full Database":
  st.subheader("All Saved Machines")
  st.dataframe(df)

# 4. DELETE CAR
elif menu == "Delete Car":
  st.subheader("Remove Vehicle from Database")
  if not df.empty and "Car Name" in df.columns:
    car_to_delete = st.selectbox(
        "Select the machine you want to remove:", df["Car Name"].dropna().unique()
    )

    if st.button(f"Delete {car_to_delete}"):
      updated_df = df[df["Car Name"] != car_to_delete]
      save_data_to_github(updated_df, f"Delete car: {car_to_delete}")
      st.success(f"{car_to_delete} removed from garage!")
      st.rerun()
  else:
    st.info("Your database is currently empty.")
