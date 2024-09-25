import pandas as pd

# Ruta al archivo CSV
<<<<<<< HEAD
archivo_csv = "../data/input/donations/202407/Global One80_Sync SalesRecipt (Donation SF).csv"
=======
archivo_csv = "../data/input/donations/202409/Global One80_Sync SalesRecipt (Donation SF).csv"
>>>>>>> dev

# Leer el archivo CSV omitiendo las primeras cuatro líneas y la última línea
datos = pd.read_csv(archivo_csv, skiprows=0, skipfooter=1, engine="python")


# Agregar nuevas columnas con valores predeterminados
datos = datos.assign(Stage="Paid", Record_Type="Sales Receipt")

# Renombrar las columnas
datos = datos.rename(
    columns={
        "Donor": "Contact: Display name as",
        "Sales receipt date": "Close Date",
        "Sales receipt number": "Quickbooks No.",
        "Record_Type": "Record Type",
    }
)


# Crear la nueva columna 'Donation Name' mediante la concatenación
datos["Donation Name"] = (
    "Sales Receipt of "
    + datos["Contact: Display name as"]
    + " on "
    + datos["Close Date"]
    + " for "
    + datos["Amount"]
    + " Quickbooks "
    + datos["Quickbooks No."]
)
datos["Amount"] = datos["Amount"].str.replace(",", "").astype(float)

# Insertar la columna 'Donation Name' al principio del DataFrame
datos.insert(0, "Donation Name", datos.pop("Donation Name"))

# Imprimir el DataFrame
print(datos)

# Exportar el DataFrame a un nuevo archivo CSV
<<<<<<< HEAD
datos.to_csv("../data/output/donations/202407/sales_receipt.csv", index=False)
=======
datos.to_csv("../data/output/donations/202409/sales_receipt.csv", index=False)
>>>>>>> dev
