import pandas as pd
import sys
import os
import logging

# Configurar el logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def generar_reporte_sin_correspondencia(registros_sin_correspondencia, periodo, ruta_base):
    """
    Genera un reporte detallado de los registros sin correspondencia
    """
    if len(registros_sin_correspondencia) == 0:
        return None
    
    # Crear resumen por donante
    resumen_donantes = registros_sin_correspondencia.groupby('Donor').agg({
        'Payment amount': ['count', 'sum'],
        'Payment date': ['min', 'max']
    }).round(2)
    
    # Aplanar los nombres de las columnas
    resumen_donantes.columns = ['Cantidad_Registros', 'Total_Monto', 'Fecha_Primera', 'Fecha_Ultima']
    resumen_donantes = resumen_donantes.reset_index()
    resumen_donantes = resumen_donantes.sort_values('Total_Monto', ascending=False)
    
    # Guardar reporte detallado
    ruta_reporte = f"{ruta_base}/reporte_sin_correspondencia_{periodo}.csv"
    resumen_donantes.to_csv(ruta_reporte, index=False)
    
    logging.info(f"Reporte detallado de registros sin correspondencia guardado en: {ruta_reporte}")
    return ruta_reporte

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

# Realizar el merge y mantener información sobre registros sin correspondencia
invoices_original_count = len(invoices)
logging.info(f"Total de registros en invoices antes del merge: {invoices_original_count}")

invoices = pd.merge(
    invoices,
    accounts[["Account Name", "Primary Contact", "Display name as"]],
    left_on="Donor",
    right_on="Display name as",
    how="left",
    indicator=True
)

# Identificar registros sin correspondencia en contacts
registros_sin_correspondencia = invoices[invoices['_merge'] == 'left_only']
cantidad_sin_correspondencia = len(registros_sin_correspondencia)

# Reportar al usuario sobre registros sin correspondencia
if cantidad_sin_correspondencia > 0:
    logging.warning(f"ATENCIÓN: {cantidad_sin_correspondencia} registros de invoices NO encontraron correspondencia en contacts")
    logging.warning("Estos registros serán procesados con información de contacto vacía")
    
    # Mostrar algunos ejemplos de los registros sin correspondencia
    print(f"\n⚠️  REGISTROS SIN CORRESPONDENCIA EN CONTACTS: {cantidad_sin_correspondencia}")
    print("Ejemplos de donantes sin correspondencia:")
    donantes_sin_correspondencia = registros_sin_correspondencia['Donor'].unique()[:10]  # Mostrar máximo 10 ejemplos
    for i, donante in enumerate(donantes_sin_correspondencia, 1):
        print(f"  {i}. {donante}")
    
    if len(donantes_sin_correspondencia) > 10:
        print(f"  ... y {len(registros_sin_correspondencia['Donor'].unique()) - 10} más")
    
    # Guardar lista completa de registros sin correspondencia para referencia
    ruta_directorio_salida = f"../data/output/donations/{periodo}"
    ruta_sin_correspondencia = f"{ruta_directorio_salida}/registros_sin_correspondencia.csv"
    registros_sin_correspondencia[['Donor', 'Payment amount', 'Payment date', 'Num']].to_csv(
        ruta_sin_correspondencia, index=False
    )
    logging.info(f"Lista completa de registros sin correspondencia guardada en: {ruta_sin_correspondencia}")
    
    # Generar reporte detallado
    generar_reporte_sin_correspondencia(registros_sin_correspondencia, periodo, ruta_directorio_salida)
else:
    logging.info("✅ Todos los registros de invoices encontraron correspondencia en contacts")

# Remover la columna indicator que ya no necesitamos
invoices = invoices.drop(columns=['_merge'])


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

# Imprimir estadísticas del procesamiento
print("\n📊 RESUMEN DEL PROCESAMIENTO:")
print(f"Total de registros en invoices (archivo base): {invoices_original_count}")
print(f"Registros procesados exitosamente: {len(invoices)}")
print(f"Registros sin correspondencia en contacts: {cantidad_sin_correspondencia}")
if cantidad_sin_correspondencia > 0:
    porcentaje_sin_correspondencia = (cantidad_sin_correspondencia / invoices_original_count) * 100
    print(f"Porcentaje sin correspondencia: {porcentaje_sin_correspondencia:.2f}%")
    print("⚠️  RECOMENDACIÓN: Revisar los archivos de registros sin correspondencia generados")

logging.info(f"Total de registros procesados: {len(invoices)}")

# Validar integridad de datos
if len(invoices) != invoices_original_count:
    logging.error("ERROR: El número de registros procesados no coincide con el número original de invoices")
    logging.error("Esto indica un problema en el procesamiento de datos")
else:
    logging.info("✅ Integridad de datos verificada: todos los registros fueron procesados")

# Calcular e imprimir la sumatoria del campo 'Payment amount'
suma_payment_amount = invoices["Payment amount"].sum()
print(f"Sumatoria del campo 'Payment amount': ${suma_payment_amount:,.2f}")

# Crear la nueva columna 'Periodo' en formato AAAA-MM
invoices["Periodo"] = pd.to_datetime(invoices["Payment date"], errors="coerce").dt.to_period('M').astype(str)

# Agrupar por 'Periodo' y calcular la suma de 'Payment amount'
resumen_periodo = invoices.groupby("Periodo")["Payment amount"].sum().reset_index()

# Imprimir la tabla de resumen
print("Resumen por periodo:")
print(resumen_periodo.to_string(index=False))