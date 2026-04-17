import os
import logging
import argparse
import smtplib
from pathlib import Path
from dotenv import load_dotenv
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import pandas as pd
from fpdf import FPDF  # Importación para fpdf2

# 1. CONFIGURACIÓN DE RUTAS Y ENTORNO
BASE_DIR = Path(__file__).parent.resolve()
load_dotenv(BASE_DIR / ".env")

# 2. CONFIGURACIÓN DE LOGGING
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def validar_csv(ruta_archivo: Path) -> pd.DataFrame:
    """
    Carga y valida el archivo CSV.
    Lanza excepciones si el archivo no existe o faltan datos críticos.
    """
    if not ruta_archivo.exists():
        raise FileNotFoundError(f"No se encontró el archivo en: {ruta_archivo}")
    
    df = pd.read_csv(ruta_archivo, encoding='utf-8-sig')
    
    if df.empty:
        raise ValueError("El archivo CSV está vacío.")
    
    columnas_necesarias = {'Producto', 'Categoria', 'Cantidad', 'Total', 'Stock'}
    if not columnas_necesarias.issubset(df.columns):
        faltan = columnas_necesarias - set(df.columns)
        raise ValueError(f"Estructura de datos inválida. Faltan columnas: {faltan}")
    
    logger.info("✅ Datos validados correctamente.")
    return df

def procesar_datos(df: pd.DataFrame):
    """Realiza el análisis de métricas y lógica de negocio."""
    total_ventas = df['Total'].sum()
    ticket_medio = df['Total'].mean()
    producto_estrella = df.loc[df['Cantidad'].idxmax(), 'Producto']
    
    # Detección de alerta de stock
    df_poco_movimiento = df[df['Stock'] > 20]
    alerta_stock = None
    if not df_poco_movimiento.empty:
        peor = df_poco_movimiento.loc[df_poco_movimiento['Cantidad'].idxmin()]
        alerta_stock = {
            "nombre": peor['Producto'],
            "stock": peor['Stock'],
            "ventas": peor['Cantidad']
        }
    
    return total_ventas, ticket_medio, producto_estrella, alerta_stock

def generar_pdf(df: pd.DataFrame, total: float, media: float, estrella: str, alerta: dict, ruta_salida: Path):
    """Genera el reporte PDF profesional con soporte Unicode si hay fuente TTF."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # Lógica de Fuente Unicode
    fuente_nombre = "helvetica"
    ruta_fuente = BASE_DIR / "DejaVuSans.ttf"
    
    if ruta_fuente.exists():
        try:
            pdf.add_font("DejaVu", "", str(ruta_fuente))
            fuente_nombre = "DejaVu"
        except Exception as e:
            logger.warning(f"No se pudo cargar fuente Unicode: {e}")

    # Diseño del PDF
    pdf.set_font(fuente_nombre, style='B', size=20)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 20, text="REPORTE OPERATIVO DE RESTAURANTE", new_x="LMARGIN", new_y="NEXT", align='C')
    
    # Resumen
    pdf.set_font(fuente_nombre, style='B', size=12)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(10)
    pdf.cell(0, 10, text=f"Total Facturado: {total:,.2f} EUR", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, text=f"Ticket Medio: {media:,.2f} EUR", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, text=f"Producto Estrella: {estrella}", new_x="LMARGIN", new_y="NEXT")
    
    # Alerta visual
    if alerta:
        pdf.ln(5)
        pdf.set_fill_color(255, 204, 204)
        pdf.set_text_color(153, 0, 0)
        pdf.set_font(fuente_nombre, style='B', size=12)
        pdf.cell(0, 15, text=f" ALERTA: Impulsar {alerta['nombre']} (Stock: {alerta['stock']})", 
                 new_x="LMARGIN", new_y="NEXT", fill=True, align='C')
        pdf.set_text_color(0, 0, 0)

    # Tabla
    pdf.ln(10)
    pdf.set_font(fuente_nombre, style='B', size=10)
    pdf.set_fill_color(230, 230, 230)
    
    col_widths = [70, 40, 30, 40]
    headers = ["Producto", "Categoría", "Cant.", "Total"]
    
    for i, h in enumerate(headers):
        pdf.cell(col_widths[i], 10, text=h, border=1, align='C', fill=True)
    pdf.ln()

    pdf.set_font(fuente_nombre, size=10)
    for _, row in df.iterrows():
        pdf.cell(col_widths[0], 10, text=str(row['Producto']), border=1)
        pdf.cell(col_widths[1], 10, text=str(row['Categoria']), border=1)
        pdf.cell(col_widths[2], 10, text=str(row['Cantidad']), border=1, align='C')
        pdf.cell(col_widths[3], 10, text=f"{row['Total']:,.2f} EUR", border=1, ln=True, align='R')
        
    pdf.output(ruta_salida)
    logger.info(f"✅ Reporte PDF generado: {ruta_salida.name}")

def enviar_email(ruta_adjunto: Path):
    """Envía el email usando configuración dinámica del .env."""
    user = os.getenv("EMAIL_USER")
    password = os.getenv("EMAIL_PASS")
    to_email = os.getenv("EMAIL_TO", user)
    host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    try:
        port = int(os.getenv("SMTP_PORT", 587))
    except (TypeError, ValueError):
        port = 587

    if not user or not password:
        logger.error("Faltan credenciales en el archivo .env")
        return

    try:
        msg = MIMEMultipart()
        msg['From'] = user
        msg['To'] = to_email
        msg['Subject'] = f"📊 Reporte de Ventas Automatizado"
        msg.attach(MIMEText("Adjunto reporte de hoy procesado por Python.", 'plain'))

        with open(ruta_adjunto, "rb") as f:
            part = MIMEApplication(f.read(), _subtype="pdf")
            part.add_header('Content-Disposition', 'attachment', filename=ruta_adjunto.name)
            msg.attach(part)

        logger.info(f"Conectando a {host}:{port}...")
        with smtplib.SMTP(host, port) as server:
            server.starttls()
            server.login(user, password)
            server.send_message(msg)
            
        logger.info(f"🚀 Email enviado con éxito a {to_email}")
    except Exception as e:
        logger.error(f"❌ Error al enviar email: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Automatizador de Reportes Operativos")
    parser.add_argument('--send-email', action='store_true', help="Activar envío por email")
    args = parser.parse_args()

    csv_path = BASE_DIR / 'ventas_restaurante.csv'
    pdf_path = BASE_DIR / 'reporte_final.pdf'

    try:
        df = validar_csv(csv_path)
        tot, med, est, alr = procesar_datos(df)
        generar_pdf(df, tot, med, est, alr, pdf_path)
        
        if args.send_email:
            enviar_email(pdf_path)
        else:
            logger.info("Envío de email omitido. Usa --send-email para activarlo.")
            
    except Exception as e:
        logger.critical(f"💥 Error fatal: {e}")