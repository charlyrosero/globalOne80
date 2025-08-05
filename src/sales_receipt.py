import os
import pandas as pd
import logging
import sys

# Configurar el logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def solicitar_periodo():
    """Solicita el período al usuario desde la consola"""
    if len(sys.argv) > 1:
        periodo = sys.argv[1]
        logging.info(f"Período recibido como parámetro: {periodo}")
    else:
        periodo = input("Ingrese el período (formato: AAAAMM, ejemplo: 202507): ").strip()
    
    # Validar formato del período
    if not periodo.isdigit() or len(periodo) != 6:
        logging.error("Error: El período debe tener formato AAAAMM (6 dígitos)")
        exit(1)
    
    return periodo

# Solicitar período
periodo = solicitar_periodo()

# Construir rutas dinámicas usando el período
archivo_csv = f"../data/input/donations/{periodo}/GLOBAL ONE80_Sales (Sales Receipt).csv"

# Validar si el archivo existe
if not os.path.exists(archivo_csv):
    logging.error(f"El archivo {archivo_csv} no fue encontrado.")
    logging.error(f"Verifique que el directorio ../data/input/donations/{periodo}/ existe y contiene el archivo.")
    exit(1)

try:
    datos = pd.read_csv(archivo_csv, engine="python")  # Elimina 'skipfooter'
    datos = datos.dropna(how='all')  # Filtra filas vacías si existen
except pd.errors.EmptyDataError:
    logging.error(f"El archivo {archivo_csv} está vacío.")
    exit(1)
except Exception as e:
    logging.error(f"Error al leer el archivo CSV: {e}")
    exit(1)

# Limpiar espacios en blanco en los nombres de columnas
datos.columns = datos.columns.str.strip()

# Agregar nuevas columnas con valores predeterminados
datos = datos.assign(Stage="Paid", Record_Type="Sales Receipt")

# Renombrar las columnas existentes si están disponibles
datos = datos.rename(
    columns={        
        "Donor": "Contact: Display name as",
        "Transaction date": "Close Date",
        "Num": "Quickbooks No.",
        "Record_Type": "Record Type",
        "Category/Product/Service amount": "Amount"
    }
)

# Validar la existencia de columnas necesarias antes de continuar
columnas_necesarias = [
    "Contact: Display name as",
    "Close Date",
    "Amount",
    "Quickbooks No."
]

for columna in columnas_necesarias:
    if columna not in datos.columns:
        logging.error(f"Error: La columna '{columna}' no está en el archivo CSV.")
        exit(1)

# Manejar valores en la columna 'Amount'
if datos["Amount"].dtype == 'object':
    datos["Amount"] = datos["Amount"].str.replace(",", "").astype(float)

# Crear la nueva columna 'Donation Name'
datos["Donation Name"] = (
    "Sales Receipt of "
    + datos["Contact: Display name as"].astype(str)
    + " on "
    + datos["Close Date"].astype(str)
    + " for "
    + datos["Amount"].astype(str)
    + " Quickbooks "
    + datos["Quickbooks No."].astype(str) + "-" + datos.index.astype(str)
)

# Reordenar las columnas para insertar 'Donation Name' al inicio
datos = datos[["Donation Name"] + [col for col in datos.columns if col != "Donation Name"]]

# Crear la nueva columna 'Periodo' en formato AAAA-MM
datos["Periodo"] = pd.to_datetime(datos["Close Date"]).dt.to_period('M').astype(str)

# Agrupar por 'Periodo' y calcular la suma de 'Amount'
resumen_periodo = datos.groupby("Periodo")["Amount"].sum().reset_index()

# Imprimir la tabla de resumen
logging.info("Resumen por periodo:")
print(resumen_periodo.to_string(index=False))


# Validar si el directorio de salida existe, sino crearlo
ruta_salida = f"../data/output/donations/{periodo}/sales_receipt.csv"
os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)

# Exportar el DataFrame a un nuevo archivo CSV
datos.to_csv(ruta_salida, index=False)

logging.info(f"Archivo procesado exitosamente. Datos guardados en: {ruta_salida}")
logging.info(f"Total de registros procesados: {len(datos)}")

