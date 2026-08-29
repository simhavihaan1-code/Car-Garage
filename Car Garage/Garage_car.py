import pandas as pd
import streamlit as st

DATA_FILE = "my_garage_db.csv"


def load_data():
  try:
    return pd.read_csv(DATA_FILE)
  except FileNotFoundError:
    return pd.DataFrame(
        columns=["Car Name", "Horsepower", "Torque (Nm)", "0-100 km/h", "Price"]
    )


df = load_data()

st.title("🏎️ Personal Garage & Spec Comparison")

menu = st.sidebar.selectbox(
    "Navigation",
    ["Add New Car", "Compare Cars", "View Full Database", "Delete Car"],
)

# 1. ADD NEW CAR
if menu == "Add New Car":
  st.subheader("Add Vehicle Specifications")
  with st.form("car_form"):
    name = st.text_input("Car Make & Model (e.g. BMW M4)")

    # Allows decimals for performance figures
    hp = st.number_input("Horsepower (BHP)", min_value=0.0, step=1.0)
    torque = st.number_input("Torque (Nm)", min_value=0.0, step=1.0)
    zero_hundred = st.number_input(
        "0-100 km/h Time (sec)", min_value=0.0, step=0.1, format="%.2f"
    )

    # st.text_input lets you type letters, symbols like ₹ / $, or decimals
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
      df = pd.concat([df, new_car], ignore_index=True)
      df.to_csv(DATA_FILE, index=False)
      st.success(f"{name} added to your database!")
      st.rerun()

# 2. COMPARE CARS
elif menu == "Compare Cars":
  st.subheader("Side-by-Side Head-to-Head")
  if not df.empty:
    selected_cars = st.multiselect(
        "Select vehicles to compare:",
        df["Car Name"].unique(),
        default=df["Car Name"].unique()[:2]
        if len(df) >= 2
        else df["Car Name"].unique(),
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
  if not df.empty:
    car_to_delete = st.selectbox(
        "Select the machine you want to remove:", df["Car Name"].unique()
    )

    if st.button(f"Delete {car_to_delete}"):
      df = df[df["Car Name"] != car_to_delete]
      df.to_csv(DATA_FILE, index=False)
      st.success(f"{car_to_delete} removed from your garage!")
      st.rerun()
  else:
    st.info("Your database is currently empty.")