# dashboard.py
import streamlit as st
import requests
import pandas as pd
from streamlit_geolocation import streamlit_geolocation   

API_URL = "http://127.0.0.1:8000"

st.title("Face Attendance Dashboard")

# ---------------- Enroll Section ----------------
st.header("Enroll New User")
name = st.text_input("Enter Name")
file = st.file_uploader("Upload Image", type=["jpg", "png"])

if st.button("Enroll"):
    if name and file:
        response = requests.post(
            f"{API_URL}/enroll",
            data={"name": name},
            files={"file": (file.name, file, file.type)}
        )
        st.success(response.json())

# ---------------- Mark Attendance Section ----------------
st.header("Mark Attendance")

# Camera capture
camera_image = st.camera_input("Take a picture for Attendance")

# Auto location (only lat/lon shown)
location = streamlit_geolocation()
lat, lon = None, None
if location and location.get("latitude") and location.get("longitude"):
    lat, lon = location["latitude"], location["longitude"]
    st.write(f"📍 Location: {lat}, {lon}")

meta = st.text_input("Meta Info")

if st.button("Mark Attendance"):
    if camera_image and lat and lon:
        bytes_data = camera_image.getvalue()

        response = requests.post(
            f"{API_URL}/mark_attendance",
            data={
                "latitude": lat,
                "longitude": lon,
                "meta": meta
            },
            files={"file": ("camera.jpg", bytes_data, "image/jpeg")}
        )
        st.json(response.json())
    else:
        st.error("Camera image or location not available!")

# ---------------- Attendance Records ----------------
st.header("Attendance Records")
limit = st.number_input("Number of records", min_value=1, value=100)
if st.button("Load Attendance"):
    response = requests.get(f"{API_URL}/attendance", params={"limit": limit})
    data = response.json()
    df = pd.DataFrame(data["items"])
    st.dataframe(df)

# ---------------- Delete User ----------------
st.header("Delete User")
del_name = st.text_input("Enter Name to Delete")

if st.button("Delete User"):
    if del_name:
        response = requests.delete(f"{API_URL}/delete_user", params={"name": del_name})
        st.json(response.json())
    else:
        st.error("Please enter a name to delete")
