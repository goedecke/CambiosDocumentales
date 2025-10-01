import requests, hashlib, os, csv, urllib3, fitz, difflib, certifi, smtplib, ssl
from datetime import datetime
from email.message import EmailMessage
from docx import Document
from openai import OpenAI
import os



# =========================
# CONFIGURACIÓN
# =========================
HIST_DIR = "historico"
CSV_URLS = "urls.csv"
EMAIL_FROM = "***@gmail.com"
EMAIL_PASS = "*****"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
EMAIL_TO = "goedecke@gmail.com"

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# =========================
# FASE 1: Descarga y validación periódica
# =========================
def leer_urls_csv(ruta_csv):
    urls = []
    with open(ruta_csv, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if "url" in row and row["url"].strip():
                urls.append(row["url"].strip())
    return urls

def descargar_pdf(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.cnbv.gob.mx/"
    }

    try:
        r = requests.get(url, headers=headers, timeout=30, verify=False)
        if r.status_code == 200:
            contenido = r.content
            hash_actual = hashlib.sha256(contenido).hexdigest()

            # Carpeta única por URL
            carpeta_url = os.path.join(HIST_DIR, hashlib.md5(url.encode()).hexdigest())
            if not os.path.exists(carpeta_url):
                os.makedirs(carpeta_url)

            archivo = os.path.join(carpeta_url, f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")

            # Guardar temporalmente
            with open(archivo, "wb") as f:
                f.write(contenido)

            # Validar contra última versión guardada
            versiones = sorted(os.listdir(carpeta_url))
            if len(versiones) > 1:
                ultima = versiones[-2]
                with open(os.path.join(carpeta_url, ultima), "rb") as f:
                    hash_ultima = hashlib.sha256(f.read()).hexdigest()

                if hash_actual == hash_ultima:
                    os.remove(archivo)  # 🔥 Eliminar porque no cambió
                    print(f"[SIN CAMBIOS] {url}")
                    return None, None

            print(f"[NUEVA VERSION] {url} -> {archivo}")
            return archivo, carpeta_url
        else:
            print(f"[ERROR {r.status_code}] {url}")
    except Exception as e:
        print(f"[EXCEPCION] {url}: {e}")

    return None, None


# =========================
# FASE 2: Comparación de versiones
# =========================
def pdf_a_texto(pdf_path):
    texto = ""
    with fitz.open(pdf_path) as doc:
        for pagina in doc:
            texto += pagina.get_text()
    return texto

def comparar_versiones(pdf_nuevo, carpeta_url):
    versiones = sorted(os.listdir(carpeta_url))
    if len(versiones) < 2:
        return "Primera versión, no hay cambios previos."

    pdf_viejo = os.path.join(carpeta_url, versiones[-2])
    texto_nuevo = pdf_a_texto(pdf_nuevo).splitlines()
    texto_viejo = pdf_a_texto(pdf_viejo).splitlines()

    diff = difflib.unified_diff(texto_viejo, texto_nuevo, lineterm="")
    return "\n".join(diff)


# =========================
# FASE 3: Interpretación semántica con Gemini
# =========================
def interpretar_cambio(diff_text):
    if not diff_text or diff_text.startswith("Primera versión"):
        return "No hay cambios previos para interpretar."
    
    prompt = f"""
    Analiza el siguiente cambio en un documento oficial:
    {diff_text}
    
    Requisitos:
    - Resume el cambio en una frase clara
    - Explica el impacto potencial
    - Da una connotación coherente con el contexto jurídico/técnico
    """

    respuesta = client.chat.completions.create(
        model="gpt-4o-mini",  # o gpt-4.1 si quieres lo más avanzado
        messages=[
            {"role": "system", "content": "Eres un asistente experto en derecho financiero y normatividad mexicana."},
            {"role": "user", "content": prompt}
        ]
    )

    return respuesta.choices[0].message.content


# =========================
# FASE 4: Generar reporte y enviar por correo
# =========================
def generar_reporte(url, diff_text, interpretacion, salida="reporte.docx"):
    doc = Document()
    doc.add_heading("Reporte de cambios", 0)
    doc.add_paragraph(f"Documento: {url}")
    doc.add_heading("Diferencias encontradas:", level=1)
    doc.add_paragraph(diff_text)
    doc.add_heading("Interpretación IA:", level=1)
    doc.add_paragraph(interpretacion)
    doc.save(salida)
    return salida

def enviar_correo(destinatario, archivo):
    msg = EmailMessage()
    msg["Subject"] = "Reporte de cambios en documento"
    msg["From"] = EMAIL_FROM
    msg["To"] = destinatario
    msg.set_content("Se adjunta el reporte con las diferencias detectadas e interpretadas.")

    with open(archivo, "rb") as f:
        msg.add_attachment(
            f.read(),
            maintype="application",
            subtype="vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename=os.path.basename(archivo)
        )

    contexto = ssl.create_default_context()
    with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=contexto) as server:
        server.login(EMAIL_FROM, EMAIL_PASS)
        server.send_message(msg)
    print(f"[EMAIL ENVIADO] a {destinatario}")


# =========================
# PROGRAMA PRINCIPAL
# =========================
if __name__ == "__main__":
    urls = leer_urls_csv(CSV_URLS)

    for url in urls:
        nuevo_pdf, carpeta_url = descargar_pdf(url)
        if nuevo_pdf:
            diff = comparar_versiones(nuevo_pdf, carpeta_url)
            interpretacion = interpretar_cambio(diff)
            reporte = generar_reporte(url, diff, interpretacion, salida=f"reporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx")
            enviar_correo(EMAIL_TO, reporte)
