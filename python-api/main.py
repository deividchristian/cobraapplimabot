from fastapi import FastAPI, UploadFile, File
import pytesseract
import cv2
import numpy as np
import re
import json
import os
from datetime import datetime

app = FastAPI()
ARCHIVO_PAGOS = "/app/pagos/registro.json"

os.makedirs("/app/pagos", exist_ok=True)
if not os.path.exists(ARCHIVO_PAGOS):
    with open(ARCHIVO_PAGOS, "w") as f:
        json.dump([], f)

def generar_variantes_imagen(image_bytes):
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    v1 = cv2.resize(img, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
    v1 = cv2.cvtColor(v1, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    v2 = clahe.apply(v1)
    v3 = cv2.adaptiveThreshold(v1, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 2)
    v1_blur = cv2.GaussianBlur(v1, (5,5), 0)
    _, v4 = cv2.threshold(v1_blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return [v1, v2, v3, v4]

def limpiar_texto(texto):
    t = texto.lower().replace('\n', ' ')
    t = re.sub(r'\s+', ' ', t)
    return t

def extraer_monto(texto):
    patrones_monto = [
        r'(?:s/|s\.|s\||s1|\$/|5/|s/.)\s*(\d{1,5}\.\d{2})',
        r'(?:s/|s\.|s\||s1|\$/|5/|s/.)\s*(\d{1,5})',
        r'(?:monto|importe|yapeaste|pagaste)[:\s]+(?:s/)?\s*(\d{1,5}\.\d{2})',
        r'(?:monto|importe|yapeaste|pagaste)[:\s]+(?:s/)?\s*(\d{1,5})'
    ]
    for patron in patrones_monto:
        coincidencias = re.findall(patron, texto)
        for c in coincidencias:
            if len(c) > 5 and '.' not in c:
                continue
            return c.replace(',', '.')
    return None

def extraer_operacion(texto):
    patron = r'(?:operaci[oó0]n|c[oó0]digo|referencia|nro\.)[:\s.-]*([a-z0-9]{6,15})'
    match = re.search(patron, texto)
    return match.group(1).upper() if match else None

def extraer_fecha(texto):
    patron = r'(\d{1,2}[-/\s]+(?:[0-1]\d|[a-z]{3,4})[-/\s]+\d{2,4})'
    match = re.search(patron, texto)
    if match:
        return match.group(1).replace('-', '/')
    return datetime.now().strftime('%d/%m/%Y')

def extraer_tipo(texto):
    if any(palabra in texto for palabra in ['yape', 'vape', 'yope', 'yop']):
        return "Yape"
    if any(palabra in texto for palabra in ['plin', 'plln', 'p1in', 'p!in', 'pln']):
        return "Plin"
    return "Desconocido"

def consolidar_datos(textos_extraidos):
    mejor_dato = {
        "monto": None, "operacion": None, "fecha": datetime.now().strftime('%d/%m/%Y'),
        "tipo": "Desconocido", "texto_raw": ""
    }
    for texto in textos_extraidos:
        t_limpio = limpiar_texto(texto)
        if not mejor_dato["monto"]:
            mejor_dato["monto"] = extraer_monto(t_limpio)
        if not mejor_dato["operacion"]:
            mejor_dato["operacion"] = extraer_operacion(t_limpio)
        if mejor_dato["tipo"] == "Desconocido":
            mejor_dato["tipo"] = extraer_tipo(t_limpio)
        if mejor_dato["monto"] and mejor_dato["tipo"] != "Desconocido":
            mejor_dato["texto_raw"] = t_limpio
            break
    return mejor_dato

@app.post("/procesar-imagen")
async def procesar_imagen(file: UploadFile = File(...)):
    image_bytes = await file.read()
    variantes = generar_variantes_imagen(image_bytes)
    textos_extraidos = []
    for img in variantes:
        textos_extraidos.append(pytesseract.image_to_string(img, lang='spa', config='--psm 4'))
        textos_extraidos.append(pytesseract.image_to_string(img, lang='spa', config='--psm 6'))
    datos = consolidar_datos(textos_extraidos)
    datos["valido"] = datos["monto"] is not None
    if datos["valido"]:
        with open(ARCHIVO_PAGOS, "r") as f:
            pagos = json.load(f)
        pagos.append(datos)
        with open(ARCHIVO_PAGOS, "w") as f:
            json.dump(pagos, f)
    return datos

@app.get("/pagos")
def listar_pagos():
    with open(ARCHIVO_PAGOS, "r") as f:
        return json.load(f)

@app.get("/reporte")
def reporte_pagos():
    with open(ARCHIVO_PAGOS, "r") as f:
        pagos = json.load(f)
    total = sum(float(p["monto"]) for p in pagos if p.get("monto"))
    return {"total_recaudado": total, "cantidad_pagos": len(pagos)}