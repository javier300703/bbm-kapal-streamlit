import streamlit as st
import requests
from geopy.distance import geodesic
import matplotlib.pyplot as plt
import pandas as pd
import folium
from streamlit_folium import st_folium
import numpy as np
import searoute as sr

# ==================== DATA KAPAL ====================

BBM_MT_PER_DAY = {
    "Tongkang": 8,
    "Tugboat": 12,
    "Bulk Carrier": 28
}

LITER_PER_MT = 1000

# ==================== DATA PELABUHAN ====================

pelabuhan_coords = {

    "Meulaboh": (4.14, 96.13),
    "Pangkalan Susu": (4.20, 98.13),
    "Belawan": (3.77, 98.68),
    "Teluk Bayur": (-0.98, 100.37),
    "Bengkulu/Pulau Baai": (-3.87, 102.29),
    "Pekanbaru": (0.51, 101.45),
    "Dumai": (1.68, 101.45),
    "Muara Sabak": (-1.01, 104.12),
    "Tarahan": (-5.47, 105.32),

    "Merak": (-5.90, 106.00),
    "Panjang": (-5.47, 105.33),
    

    "Muara Pantai": (-1.02, 117.37),
    "Balikpapan": (-1.27, 116.83),
    "Sangkulirang": (1.20, 118.10),
    "Tanjung Bara/Tersus Pt. Kaltim Prima Coal": (0.20, 117.50),
    "Tarakan": (3.30, 117.60),
    "Tanjung Pemancingan": (1.52, 117.17),
    "Muara Berau": (0.26, 117.62),
    "Teluk Adang/Adang Bay": (-1.70, 116.70),
    "Bunati": (-3.85, 115.53),
    "Taboneo": (-3.79, 114.52),
    "Asam-Asam": (-3.90, 115.55),
    "Banjarmasin": (-3.30, 114.60),
    "Samarinda": (-0.50, 117.15),

    "Balantang/Malili": (-2.57, 121.10),
    "Bahodopi": (-2.84, 121.25),
    "Morowali": (-2.00, 121.35),
    "Kendari/Bungkutoko": (-3.95, 122.50),
    "Garongkong": (-4.25, 119.35),
    "Molawe": (-3.00, 122.20),
    "Morosi": (-3.90, 122.70),

    "Weda": (0.45, 129.45),
    "Obi Island": (-1.50, 129.00),

    "Manokwari": (-0.86, 134.06)
}

# ==================== KELOMPOK WILAYAH ====================

pelabuhan_wilayah = {

    "Sumatra": [
        "Meulaboh","Pangkalan Susu","Belawan","Teluk Bayur",
        "Bengkulu/Pulau Baai","Pekanbaru","Dumai","Muara Sabak","Tarahan"
    ],

    "Jawa": [
        "Merak","Panjang"
    ],

    "Kalimantan": [
        "Muara Pantai","Balikpapan","Sangkulirang",
        "Tanjung Bara/Tersus Pt. Kaltim Prima Coal",
        "Tarakan","Tanjung Pemancingan","Muara Berau",
        "Teluk Adang/Adang Bay","Bunati","Taboneo",
        "Asam-Asam","Banjarmasin","Samarinda"
    ],

    "Sulawesi": [
        "Balantang/Malili","Bahodopi","Morowali",
        "Kendari/Bungkutoko","Garongkong","Molawe","Morosi"
    ],

    "Maluku": [
        "Weda","Obi Island"
    ],

    "Papua": [
        "Manokwari"
    ]
}

# ==================== FUNGSI ====================

def convert_hours_to_days_hours(hours):
    days = int(hours // 24)
    remaining_hours = int(hours % 24)
    return f"{days} hari {remaining_hours} jam"

def get_weather_forecast(lat, lon):

    api_key = "JSKA26VAHGXNCSJKR86FW27F9"

    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{lat},{lon}/next7days?key={api_key}&unitGroup=metric"

    response = requests.get(url)

    if response.status_code == 200:
        return response.json()["days"]

    return []

# ==================== UI ====================

st.title("🚢 Sistem Estimasi Konsumsi BBM Kapal Batubara")

jenis_kapal = st.selectbox("Jenis Kapal", list(BBM_MT_PER_DAY.keys()))

# pilih wilayah dulu
wilayah_asal = st.selectbox("Wilayah Pelabuhan Asal", list(pelabuhan_wilayah.keys()))
pelabuhan_asal = st.selectbox("Pelabuhan Asal", pelabuhan_wilayah[wilayah_asal])

wilayah_tujuan = st.selectbox("Wilayah Pelabuhan Tujuan", list(pelabuhan_wilayah.keys()))
pelabuhan_tujuan = st.selectbox("Pelabuhan Tujuan", pelabuhan_wilayah[wilayah_tujuan])

kecepatan = st.slider("Kecepatan Kapal (knot)",1,20,10)
muatan = st.number_input("Muatan Kapal (ton)",1000,100000,10000)
harga_bbm = st.number_input("Harga BBM per Liter (Rp)",1000,50000,13800)

st.markdown("### 🌊 Kondisi Laut")

arus_laut = st.number_input("Kecepatan Arus Laut (knot)",0.0,10.0,0.0)
tinggi_gelombang = st.number_input("Tinggi Gelombang Laut (meter)",0.0,10.0,0.0)

cuaca = st.selectbox("Kondisi Cuaca",["Cerah","Berawan","Hujan","Badai"])

# ==================== PERHITUNGAN ====================

if pelabuhan_asal != pelabuhan_tujuan:

    asal_coord = pelabuhan_coords[pelabuhan_asal]
    tujuan_coord = pelabuhan_coords[pelabuhan_tujuan]

    origin = [asal_coord[1], asal_coord[0]]
    destination = [tujuan_coord[1], tujuan_coord[0]]

    route = sr.searoute(origin, destination)

    # ==================== JARAK ====================
    jarak_km = route.properties['length']
    jarak_searoute = jarak_km * 0.539957  # KM ke NM

    # JARAK LURUS (VALIDASI)
    jarak_lurus = geodesic(asal_coord, tujuan_coord).nautical

    # VALIDASI JARAK 
    if jarak_searoute > jarak_lurus * 1.3:
        st.warning("Jalur terlalu panjang, dilakukan koreksi jarak")
        jarak = jarak_lurus * 1.3
    else:
        jarak = jarak_searoute

    # ==================== KECEPATAN ====================
    kecepatan_efektif = kecepatan * (1 - (arus_laut / 20))
    kecepatan_efektif = max(kecepatan_efektif, 1)

    waktu_jam = jarak / kecepatan_efektif
    waktu_str = convert_hours_to_days_hours(waktu_jam)
    waktu_hari = waktu_jam / 24

    # ==================== FUEL ====================
    fuel_rate = BBM_MT_PER_DAY[jenis_kapal]

    # pengaruh kecepatan
    fuel_rate = fuel_rate * (kecepatan / 10)

    # ==================== FAKTOR ====================
    faktor_gelombang = 1 + (tinggi_gelombang * 0.1)

    faktor_cuaca = {
        "Cerah": 1.0,
        "Berawan": 1.05,
        "Hujan": 1.15,
        "Badai": 1.3
    }[cuaca]

    fuel_rate_final = fuel_rate * faktor_gelombang * faktor_cuaca

    faktor_muatan = 1 + (muatan / 1000000)

    # ==================== HASIL ====================
    konsumsi_mt = fuel_rate_final * waktu_hari * faktor_muatan
    konsumsi_liter = konsumsi_mt * LITER_PER_MT
    estimasi_biaya = konsumsi_liter * harga_bbm

    # ==================== OUTPUT ====================
    st.success(f"Jarak Lurus : {jarak_lurus:.2f} NM")
    st.success(f"Jarak Jalur Laut : {jarak_searoute:.2f} NM")
    st.success(f"Jarak Digunakan : {jarak:.2f} NM")

    st.success(f"Waktu Tempuh : {waktu_str}")
    st.success(f"Konsumsi BBM : {konsumsi_mt:.2f} MT")
    st.success(f"Konsumsi BBM : {konsumsi_liter:,.0f} Liter")
    st.success(f"Estimasi Biaya BBM : Rp {estimasi_biaya:,.0f}")

    # ==================== PETA ====================

    st.subheader("Peta Jalur Kapal")

    mid_lat = (asal_coord[0]+tujuan_coord[0])/2
    mid_lon = (asal_coord[1]+tujuan_coord[1])/2

    m = folium.Map(location=[mid_lat,mid_lon],zoom_start=5)

    folium.Marker(asal_coord,popup="Pelabuhan Asal").add_to(m)
    folium.Marker(tujuan_coord,popup="Pelabuhan Tujuan").add_to(m)

    route_coords = route.geometry['coordinates']
    route_latlon = [(coord[1], coord[0]) for coord in route_coords]

    folium.PolyLine(route_latlon,color="blue",weight=3).add_to(m)

    st_folium(m,width=700)

    # ==================== CUACA ====================

    st.subheader("Prakiraan Cuaca 7 Hari")

    cuaca_7hari = get_weather_forecast(*tujuan_coord)

    if cuaca_7hari:

        df = pd.DataFrame(cuaca_7hari)[["datetime","tempmax","tempmin","description","windspeed"]]
        st.dataframe(df)

else:

    st.warning("Pelabuhan asal dan tujuan tidak boleh sama")

st.caption("© Javier Sistem Prediksi Konsumsi BBM Kapal Batubara")