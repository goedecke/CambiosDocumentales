# 📑 Monitor de Cambios en Documentos Oficiales

Este proyecto en **Python** permite monitorear periódicamente documentos PDF publicados en línea (por ejemplo, normativas de la CNBV u otros entes oficiales).  
El sistema descarga los documentos, detecta cambios entre versiones, interpreta las diferencias con **ChatGPT**, genera un reporte en Word y lo envía automáticamente por correo electrónico.

---

## 🚀 Características principales

- 📥 **Descarga periódica de PDFs** desde URLs definidas en un CSV.  
- 🔍 **Detección de cambios** con comparación línea por línea (hash + diff).  
- 🤖 **Interpretación semántica automática** con ChatGPT (OpenAI API).  
- 📝 **Generación de reporte DOCX** con diferencias e interpretación.  
- 📧 **Notificación automática por correo** con el reporte adjunto.  

---

## 📂 Estructura del proyecto

```
.
├── historico/          # Carpeta donde se almacenan las versiones descargadas
├── urls.csv            # Archivo con listado de URLs a monitorear
├── test.py             # Script principal del sistema
├── requirements.txt    # Dependencias del proyecto
├── diagrama_aplicativo.png   # Diagrama de arquitectura
└── README.md           # Este archivo
```

---

## 📊 Diagrama de arquitectura

El flujo de alto nivel del sistema es el siguiente:

![Diagrama del aplicativo](diagrama_aplicativo.png)

---

## ⚙️ Instalación y uso

1. **Clonar el repositorio**
   ```bash
   git clone https://github.com/tu_usuario/monitor-pdf.git
   cd monitor-pdf
   ```

2. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configurar API Key de OpenAI**
   - Crear una cuenta en [OpenAI](https://platform.openai.com/).
   - Generar tu API Key en [API Keys](https://platform.openai.com/account/api-keys).
   - Guardarla como variable de entorno:
     ```bash
     export OPENAI_API_KEY="sk-tu-clave"
     ```
     (en Windows PowerShell)
     ```powershell
     setx OPENAI_API_KEY "sk-tu-clave"
     ```

4. **Editar configuración de correo**
   - Abrir `test.py` y ajustar:
     ```python
     EMAIL_FROM = "tu_correo@gmail.com"
     EMAIL_PASS = "contraseña_de_aplicacion"
     EMAIL_TO   = "destinatario@dominio.com"
     ```

   ⚠️ Importante: usa **contraseñas de aplicación de Gmail**, no la contraseña normal de tu cuenta.

5. **Ejecutar el sistema**
   ```bash
   python test.py
   ```

---

## 📌 Requisitos

- Python 3.10+
- Librerías (incluidas en `requirements.txt`):
  - openai
  - requests
  - python-docx
  - PyMuPDF
  - urllib3
  - certifi

---

## 📧 Contacto

Desarrollado por **Werner Ernesto Goedecke Rodríguez**  
Si encuentras errores o mejoras, por favor abre un **issue** o un **pull request** en el repositorio.  
