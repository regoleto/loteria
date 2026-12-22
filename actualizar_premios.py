import json
import os
import urllib.request
from datetime import datetime, timezone

# URL_RESUMEN = "https://api.elpais.com/ws/LoteriaNavidadPremiados?s=1"
ARCHIVO_SALIDA = "premios.json"
# URL_RESUMEN = "https://api-loteria.pabloclementeperez.com/output/LoteriaNavidadStatus.json"
URL_RESUMEN = "https://api-loteria.pabloclementeperez.com/output/LoteriaNavidad.json"


def obtener_premios():
    req = urllib.request.Request(
        URL_RESUMEN,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        texto = resp.read().decode("utf-8").strip()

    # La API de El País devuelve "premios={...}". Quitamos el prefijo.
    if "=" in texto:
        texto = texto.split("=", 1)[1]

    datos = json.loads(texto)
    datos["ultima_actualizacion_utc"] = datetime.now(timezone.utc).isoformat()
    return datos

if __name__ == "__main__":
    try:
        datos = obtener_premios()

        # Si la API devuelve un error (ej: sorteo cerrado o caída temporal),
        # NO sobrescribimos premios.json si ya existe uno válido.
        if "error" in datos and os.path.exists(ARCHIVO_SALIDA):
            print(f"La API devolvió error ({datos.get('error')}). Se conserva el último premios.json válido.")
            raise SystemExit(0)

        with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
        print("Archivo premios.json actualizado correctamente.")

    except Exception as e:
        print(f"Error al obtener premios: {e}. Se conserva el archivo anterior si existe.")
        raise SystemExit(0)
