import pandas as pd
import sys
import os
import logging

# Configurar el logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def solicitar_periodo():
    """Solicita el período al usuario desde la consola"""
    if len(sys.argv) > 1:
        periodo = sys.argv[1]
        logging.info(f"Período recibido como parámetro: {periodo}")
    else:
        periodo = input("Ingrese el período (formato: AAAAMM, ejemplo: 202506): ").strip()
    
    # Validar formato del período
    if not periodo.isdigit() or len(periodo) != 6:
        logging.error("Error: El período debe tener formato AAAAMM (6 dígitos)")
        exit(1)
    
    return periodo

# Solicitar período
periodo = solicitar_periodo()

# Definir rutas a los archivos CSV usando el período
invoices_csv = f"../data/input/donations/{periodo}/GLOBAL ONE80_Sales (Invoices).csv"
contacts_csv = "../data/input/contacts/Primary_Contact_+_Account_Name.csv"

# Validar si el archivo de invoices existe
if not os.path.exists(invoices_csv):
    logging.error(f"El archivo {invoices_csv} no fue encontrado.")
    logging.error(f"Verifique que el directorio ../data/input/donations/{periodo}/ existe y contiene el archivo.")
    exit(1)

# Validar si el archivo de contactos existe
if not os.path.exists(contacts_csv):
    logging.error(f"El archivo {contacts_csv} no fue encontrado.")
    exit(1)


# Leer archivos CSV omitiendo las primeras cuatro líneas y la última línea
try:
    invoices = pd.read_csv(invoices_csv, skiprows=0, skipfooter=0, engine="python")
    accounts = pd.read_csv(contacts_csv, skiprows=0, skipfooter=0, engine="python")
    logging.info(f"Archivos CSV leídos exitosamente")
except Exception as e:
    logging.error(f"Error al leer los archivos CSV: {e}")
    exit(1)


invoices.rename(
    columns={        
        "Amount": "Payment amount",
        "Transaction date": "Payment date",
    },
    inplace=True,
)

# Convertir 'Date' a datetime para extraer el año y el periodo
# invoices["Payment date"] = pd.to_datetime(
#     invoices["Payment date"], errors="coerce"
# )



invoices["Payment amount"] = invoices["Payment amount"].replace("[\$,]", "", regex=True).astype(float)
# Asegurar que los tipos de las columnas a unir sean consistentes
invoices["Payment amount"] = invoices["Payment amount"].astype(str).str.replace(",", "").astype(float)


# Reemplazar valores '--' en la columna 'Payment method' por 'Not Available'
invoices["Payment method"] = invoices["Payment method"].replace("--", "Not Available")

#invoices["Transaction number"] = invoices["Num"].fillna("")

invoices["Payment amount"] = invoices["Payment amount"].astype(int)

# Convierte la columna "fecha_actual" a formato datetime
#invoices["Payment date"] = pd.to_datetime(invoices["Payment date"])

# Cambia el formato de la fecha a "MM/DD/YYYY"
#invoices["Payment date"] = invoices["Payment date"].dt.strftime("%m/%d/%Y")


# Agregar nuevas columnas con valores predeterminados
# invoices['Record Type'] = 'Invoice'
# invoices['Stage'] = 'Open'

# Renombrar columnas

# Amount,Transaction date,Donor,Payment method,First name,Last name,Transaction number

invoices = pd.merge(
    invoices,
    accounts[["Account Name", "Primary Contact", "Display name as"]],
    left_on="Donor",
    right_on="Display name as",
    how="left",
)


# FOR INVOICES
invoices["Opportunity: Donation Name"] = (
    "Invoice of "
    + invoices["Primary Contact"]
    + " on "
    + invoices["Payment date"].astype(str)
    + " for $"
    + invoices["Payment amount"].astype(str)
    + " ("
    + invoices["Num"].astype(str) + "-" + invoices.index.astype(str)
    + ")"
)
#Payment amount,Payment date,Donor,Payment method,Transaction number

invoices["Num"]= invoices["Num"].astype(str) + "-" + invoices.index.astype(str)

invoices.rename(
    columns={
        "Donor": "Primary Contact: Display name as",        
        "Num": "Quickbooks No.",
        "Payment method": "Payment Method: Payment Method Name",
        "Category/Product/Service amount": "Payment Amount",
    },
    inplace=True,
)


invoices["Opportunity: Donation Name"] = invoices["Opportunity: Donation Name"].str[
    :120
]

""" 
#FOR PAYMENTS
invoices['Donation Name'] = (
    "Invoice of " + invoices['Primary Contact']  + " (" + invoices['Account Name'] + ")" +  
    " on " + invoices['Close Date'].astype(str) + " for $" + invoices['Amount'].astype(str) +
    " (Quickbooks No. " + invoices['Quickbooks No.'] + ")"
)
"""
invoices = invoices.drop(columns=['Account Name','Primary Contact','Display name as'])

# Invoice of Larry Fox (New Life Community Church) on 01/08/2019 for $225 (QuickBooks No. 4193)


# Función para exportar archivos por año
def export_by_year(df, start_year, end_year, output_dir):
    for year in range(start_year, end_year + 1):
        # Asegúrate de que 'Close Date' esté en formato datetime
        df["Close Date"] = pd.to_datetime(df["Close Date"], errors="coerce")

        # Filtra el DataFrame por el año especificado
        year_df = df[df["Close Date"].dt.year == year]

        # Verifica si el DataFrame filtrado no está vacío antes de exportar
        if not year_df.empty:
            # Exporta el DataFrame a un archivo CSV
            year_df.to_csv(f"{output_dir}/invoice_{year}.csv", index=False)


# Exportar DataFrames por año desde 2019 hasta 2024
# export_by_year(invoices, 2024, 2024, "../data/output")

# Validar si el directorio de salida existe, sino crearlo
ruta_salida = f"../data/output/donations/{periodo}/payments.csv"
os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)

invoices.to_csv(ruta_salida, index=False)
# print(invoices)

logging.info(f"Archivo procesado exitosamente. Datos guardados en: {ruta_salida}")

# Imprimir la cantidad de registros creados
print(f"Cantidad de registros creados: {len(invoices)}")
logging.info(f"Total de registros procesados: {len(invoices)}")

# Calcular e imprimir la sumatoria del campo 'Payment amount'
suma_payment_amount = invoices["Payment amount"].sum()
print(f"Sumatoria del campo 'Payment amount': {suma_payment_amount}")

# Crear la nueva columna 'Periodo' en formato AAAA-MM
invoices["Periodo"] = pd.to_datetime(invoices["Payment date"], errors="coerce").dt.to_period('M').astype(str)

# Agrupar por 'Periodo' y calcular la suma de 'Payment amount'
resumen_periodo = invoices.groupby("Periodo")["Payment amount"].sum().reset_index()

# Imprimir la tabla de resumen
print("Resumen por periodo:")
print(resumen_periodo.to_string(index=False))