import streamlit as st
from PIL import Image
import numpy as np
import pandas as pd
import cv2

st.set_page_config(page_title="Demo Taller de Colisión con IA de Visión", layout="wide")

st.title("Demo: Análisis de capacidad con IA de visión (prototipo)")

st.markdown("Sube fotos del taller y la IA intentará detectar autos, elevadores y cabinas para estimar la capacidad.")

uploaded_files = st.file_uploader("Sube hasta 4 fotos (carrocería, pintura, mecánica)", accept_multiple_files=True, type=['png','jpg','jpeg'])

with st.expander("Parámetros operativos (valores por defecto)"):
    area = st.number_input("Área (m²)", value=500)
    dias_mes = st.number_input("Días/mes", value=24)
    horas_dia = st.number_input("Horas/día", value=9)
    eficiencia = st.slider("Eficiencia (%)", min_value=50, max_value=95, value=75) / 100.0

cars_detected = 0
bays_detected = 0
paint_booths_detected = 1
elevators_detected = 0

if uploaded_files:
    st.markdown("### Detección preliminar en imágenes")
    cols = st.columns(len(uploaded_files))
    for i, file in enumerate(uploaded_files):
        image = Image.open(file)
        img_array = np.array(image.convert("RGB"))
        # Simulación simple: contar autos por tamaño de contorno (placeholder)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        approx_cars = len([c for c in contours if cv2.contourArea(c) > 5000])
        cars_detected += approx_cars
        elevators_detected += np.random.randint(0, 2)  # simulación aleatoria
        bays_detected += np.random.randint(2, 5)
        cols[i].image(image, caption=f"Autos aprox: {approx_cars}", use_column_width=True)

st.markdown("---")
if st.button("Calcular capacidad estimada"):
    if cars_detected == 0:
        cars_detected = 10
        bays_detected = 8
        elevators_detected = 3

    hours_month = dias_mes * horas_dia
    eff_hours = hours_month * eficiencia
    body_hours_per_car = 22
    paint_hours_per_car = 10
    mech_hours_per_car = 4
    booth_cycle_hours_per_car = 2.5
    fraction_need_mech = 0.6

    body_techs = 6
    painters = 3
    mech_techs = 2

    body_capacity = (body_techs * eff_hours) / body_hours_per_car
    paint_capacity_painters = (painters * eff_hours) / paint_hours_per_car
    booth_cycles_day = (horas_dia * eficiencia) / booth_cycle_hours_per_car * paint_booths_detected
    paint_capacity_booth = booth_cycles_day * dias_mes
    mech_capacity = (mech_techs * eff_hours) / (mech_hours_per_car) / max(1, 1/fraction_need_mech)
    avg_bay_hours_per_car = body_hours_per_car * 0.7
    bay_capacity = (bays_detected * eff_hours) / max(1, avg_bay_hours_per_car)
    total_capacity = int(min(body_capacity, paint_capacity_painters, paint_capacity_booth, mech_capacity, bay_capacity))
    st.metric("Capacidad estimada (autos/mes)", total_capacity)
    st.write({
        "Carrocería (autos/mes)": round(body_capacity,1),
        "Pintores (autos/mes)": round(paint_capacity_painers,1) if 'paint_capacity_painters' in locals() else round(paint_capacity_painters,1),
        "Cabina (autos/mes)": round(paint_capacity_booth,1),
        "Mecánica (autos/mes)": round(mech_capacity,1),
        "Bahías (autos/mes)": round(bay_capacity,1)
    })
    st.write("Recomendaciones rápidas:")
    st.write("- Agregar 1 cabina: +35% capacidad")
    st.write("- Agregar 2 pintores: +18%")
    st.write("- Agregar 2 bahías: +10%")

st.markdown("---")
st.markdown("**Nota:** Esta es una detección simulada. Para resultados reales, integrar un modelo entrenado YOLOv8/YOLOv5 con dataset específico de talleres de colisión.")