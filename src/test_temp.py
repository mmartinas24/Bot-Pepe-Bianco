import requests
from bs4 import BeautifulSoup
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "https://meteo.fcaglp.unlp.edu.ar/davis/campo/campo.htm"

def obtener_temp_max():
    try:
        response = requests.get(URL, timeout=10, verify=False)
        soup = BeautifulSoup(response.text, "html.parser")

        filas = soup.find_all("tr")

        for fila in filas:
            celdas = fila.find_all("td")

            # necesitamos exactamente 3 columnas (Diaria, min, max)
            if len(celdas) == 3:
                etiqueta = celdas[0].get_text(strip=True)

                if etiqueta == "Diaria":
                    temp_min = celdas[1].get_text(strip=True)
                    temp_max = celdas[2].get_text(strip=True)

                    print("DEBUG:", etiqueta, temp_min, temp_max)
                    return temp_max

        return None

    except Exception as e:
        print("Error:", e)
        return None


if __name__ == "__main__":
    temp = obtener_temp_max()

    if temp:
        print(f"Temperatura máxima de hoy: {temp}")
    else:
        print("No se pudo obtener la temperatura")