import os
import pandas as pd

# Rutas a los archivos
archivo_excel1 = "../data/input/anual_report/GO80 lista de lideres diciembre 2024.xlsx"
archivo_csv2 = "../data/input/anual_report/Primary_Contact_+_Account_Name_2025-01-07_2123.csv"
ruta_salida = "../data/input/anual_report/merged_output.csv"

# Leer los archivos
excel1 = pd.read_excel(archivo_excel1)
csv2 = pd.read_csv(archivo_csv2)

# Limpiar espacios en blanco en los nombres de columnas
excel1.columns = excel1.columns.str.strip()
csv2.columns = csv2.columns.str.strip()

# Unir los archivos por la columna 'Email'
resultado = pd.merge(excel1, csv2[['Email', 'Total Gifts']], on='Email', how='left')

# Validar si el directorio de salida existe, sino crearlo
os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)

# Exportar el resultado a un nuevo archivo CSV
resultado.to_csv(ruta_salida, index=False)

# Imprimir el resultado
print(resultado)
