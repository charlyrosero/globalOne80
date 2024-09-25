import pandas as pd

# Definir rutas a los archivos CSV
<<<<<<< HEAD
invoices_csv = "../data/input/donations/202407/Global One80_Sync Payment (Payment SF).csv"
contacts_csv = "../data/input/accounts/Primary_Contact_+_Account_Name.csv"
=======
invoices_csv = "../data/input/donations/202409/Global One80_Sync Payment (Payment SF).csv"
contacts_csv = "../data/input/contacts/Primary_Contact_+_Account_Name.csv"
>>>>>>> dev


# Leer archivos CSV omitiendo las primeras cuatro líneas y la última línea
invoices = pd.read_csv(invoices_csv, skiprows=0, skipfooter=0, engine="python")
accounts = pd.read_csv(contacts_csv, skiprows=0, skipfooter=0, engine="python")


# Convertir 'Date' a datetime para extraer el año y el periodo
invoices["Transaction date"] = pd.to_datetime(
    invoices["Transaction date"], errors="coerce"
)

invoices["Amount"] = invoices["Amount"].replace("[\$,]", "", regex=True).astype(float)
# Asegurar que los tipos de las columnas a unir sean consistentes
invoices["Amount"] = invoices["Amount"].astype(str).str.replace(",", "").astype(float)


# Reemplazar valores '--' en la columna 'Payment method' por 'Not Available'
invoices["Payment method"] = invoices["Payment method"].replace("--", "Not Available")

<<<<<<< HEAD
=======
invoices["Transaction number"] = invoices["Transaction number"].fillna("")

>>>>>>> dev
invoices["Amount"] = invoices["Amount"].astype(int)

# Convierte la columna "fecha_actual" a formato datetime
invoices["Transaction date"] = pd.to_datetime(invoices["Transaction date"])

# Cambia el formato de la fecha a "MM/DD/YYYY"
invoices["Transaction date"] = invoices["Transaction date"].dt.strftime("%m/%d/%Y")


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

<<<<<<< HEAD
#


# FOR INVOICES
invoices["Opportunity: Donation Name"] = (
    "Invoice of "
    + invoices["Primary Contact"]
    + " on "
    + invoices["Transaction date"].astype(str)
    + " for $"
    + invoices["Amount"].astype(str)
    + " ("
    + invoices["Transaction number"].astype(str)
    + ")"
)

invoices.rename(
    columns={
        "Donor": "Contact: Display name as,",
        "Transaction date": "Payment Date",
        "Transaction number": "Quickbooks No.",
        "Payment method": "Payment Method: Payment Method Name",
        "Amount": "Payment Amount",
    },
    inplace=True,
)


=======

# FOR INVOICES
invoices["Opportunity: Donation Name"] = (
    "Invoice of "
    + invoices["Primary Contact"]
    + " on "
    + invoices["Transaction date"].astype(str)
    + " for $"
    + invoices["Amount"].astype(str)
    + " ("
    + invoices["Transaction number"].astype(str)
    + ")"
)

invoices.rename(
    columns={
        "Donor": "Primary Contact: Display name as",
        "Transaction date": "Payment Date",
        "Transaction number": "Quickbooks No.",
        "Payment method": "Payment Method: Payment Method Name",
        "Amount": "Payment Amount",
    },
    inplace=True,
)


>>>>>>> dev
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
<<<<<<< HEAD
# invoices = invoices.drop(columns=['Account Name','Primary Contact','Display name as'])
=======
invoices = invoices.drop(columns=['Account Name','Primary Contact','Display name as'])
>>>>>>> dev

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
<<<<<<< HEAD
invoices.to_csv("../data/output/donations/202407/payments.csv", index=False)
=======
invoices.to_csv("../data/output/donations/202409/payments.csv", index=False)
>>>>>>> dev
# print(invoices)
