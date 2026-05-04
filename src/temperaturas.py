import requests
from bs4 import BeautifulSoup
from datetime import datetime
import os
import json
import gspread
from google.oauth2.service_account import Credentials
import urllib3

# desactiva warning SSL (necesario para esta web)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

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
# OBTENER TEMPERATURAS (FIX REAL)
# -------------------------------
def obtener_temperaturas():
    try:
        response = requests.get(URL_METEO, timeout=15, verify=False)
        soup = BeautifulSoup(response.text, "html.parser")

        filas = soup.find_all("tr")

        for fila in filas:
            celdas = fila.find_all("td")

            # buscamos la fila EXACTA: Diaria | min | max
            if len(celdas) == 3:
                etiqueta = celdas[0].get_text(strip=True)

                if etiqueta == "Diaria":
                    temp_min = celdas[1].get_text(strip=True)
                    temp_max = celdas[2].get_text(strip=True)

                    print(f"DEBUG: {temp_min} / {temp_max}")
                    return temp_min, temp_max

        return None, None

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
# MAIN (sin reintentos, lo hace Render)
# -------------------------------
if __name__ == "__main__":
    temp_min, temp_max = obtener_temperaturas()
    guardar_datos(temp_min, temp_max)