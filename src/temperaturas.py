import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import os
import json
import gspread
from google.oauth2.service_account import Credentials

URL_METEO = "https://meteo.fcaglp.unlp.edu.ar/davis/campo/campo.htm"
GOOGLE_SHEET_URL = "PEGÁ_ACÁ_TU_URL_DE_GOOGLE_SHEETS"

# -------------------------------
# CONEXIÓN GOOGLE SHEETS
# -------------------------------
scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds_dict = json.loads(os.environ["GOOGLE_CREDENTIALS"])
creds = Credentials.from_service_account_info(creds_dict, scopes=scope)
client = gspread.authorize(creds)

sheet = client.open_by_url(GOOGLE_SHEET_URL).sheet1

# -------------------------------
# OBTENER TEMPERATURAS
# -------------------------------
def obtener_temperaturas():
    try:
        response = requests.get(URL_METEO, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        texto = soup.get_text(separator="\n")

        temp_min = None
        temp_max = None

        for linea in texto.split("\n"):
            linea = linea.strip()

            if "Mínima diaria" in linea:
                temp_min = linea.split(":")[-1].strip()

            if "Máxima diaria" in linea:
                temp_max = linea.split(":")[-1].strip()

        return temp_min, temp_max

    except Exception as e:
        print(f"Error obteniendo temperaturas: {e}")
        return None, None

# -------------------------------
# VERIFICAR SI YA EXISTE FECHA
# -------------------------------
def ya_existe_fecha(fecha):
    fechas = sheet.col_values(1)
    return fecha in fechas

# -------------------------------
# GUARDAR DATOS
# -------------------------------
def guardar_datos(temp_min, temp_max):
    hoy = datetime.now().strftime("%Y-%m-%d")

    if ya_existe_fecha(hoy):
        print("Ya existe registro para hoy.")
        return

    fila = [
        hoy,
        temp_min if temp_min else "ERROR",
        temp_max if temp_max else "ERROR"
    ]

    sheet.append_row(fila)
    print("Datos guardados correctamente.")

# -------------------------------
# REINTENTOS
# -------------------------------
def ejecutar_con_reintentos():
    intentos = 1

    for i in range(intentos):
        print(f"Intento {i+1}...")
        temp_min, temp_max = obtener_temperaturas()

        if temp_min and temp_max:
            guardar_datos(temp_min, temp_max)
            return

    guardar_datos(None, None)
    print("No se pudo obtener la información. Se guardó ERROR.")

# -------------------------------
# MAIN
# -------------------------------
if __name__ == "__main__":
    ejecutar_con_reintentos()