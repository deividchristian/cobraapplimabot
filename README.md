# 🤖 CobrApp Lima Bot - Sistema de Automatización de Pagos

CobrApp Lima Bot es un sistema automatizado diseñado para procesar, validar y registrar comprobantes de pago (Yape y Plin) enviados a través de Telegram. Utiliza Visión Artificial (OCR) para extraer los datos financieros y orquesta todo el flujo mediante n8n hasta su almacenamiento en Google Sheets.

## 🚀 Características Principales

*   **Recepción multicanal:** Integración directa con Telegram Bot API para recibir imágenes en tiempo real.
*   **Motor OCR Avanzado:** API en Python (FastAPI) con OpenCV y Tesseract configurada con algoritmos de Umbralización Adaptativa (CLAHE) para leer capturas de pantalla de baja calidad, fondos degradados (Yape) y textos claros (Plin).
*   **Extracción de Datos Inteligente:** Uso de Expresiones Regulares (Regex) para identificar montos, números de operación (alfanuméricos) y fechas, ignorando falsos positivos.
*   **Base de Datos en la Nube:** Conexión automatizada con Google Sheets para el registro contable instantáneo.
*   **Reportes Programados:** Generación automática de un reporte de cuadre diario (11:59 PM) con el total recaudado.

## 🛠️ Arquitectura y Tecnologías

El proyecto está construido bajo una arquitectura de microservicios usando contenedores:
*   **[n8n](https://n8n.io/):** Motor de automatización y orquestación del flujo de trabajo.
*   **[Python 3.9 & FastAPI](https://fastapi.tiangolo.com/):** Backend para el procesamiento de imágenes.
*   **[OpenCV](https://opencv.org/) & [Tesseract](https://github.com/tesseract-ocr/tesseract):** Visión artificial y Reconocimiento Óptico de Caracteres.
*   **[Docker & Docker Compose](https://www.docker.com/):** Contenerización de los servicios.
*   **Pinggy:** Túnel seguro para exponer webhooks locales hacia internet.

## 📂 Estructura del Proyecto

\`\`\`text
cobrapp/
├── docker-compose.yml       # Configuración de servicios (n8n y Python)
├── Dockerfile               # Instrucciones de construcción de la imagen Python
├── main.py                  # Lógica del motor OCR y API de FastAPI
├── requirements.txt         # Dependencias de Python
├── flujo_n8n.json           # Exportación del workflow de n8n
└── pagos/                   # Volumen persistente para registros temporales
\`\`\`

## ⚙️ Instalación y Despliegue

1. Clonar el repositorio:
   \`\`\`bash
   git clone https://github.com/deividchristian/cobraapplimabot.git
   \`\`\`
2. Configurar el archivo `docker-compose.yml` con el token del Bot de Telegram y las credenciales.
3. Levantar los contenedores:
   \`\`\`bash
   docker-compose up -d --build
   \`\`\`
4. Importar el archivo `flujo_n8n.json` en la interfaz local de n8n.