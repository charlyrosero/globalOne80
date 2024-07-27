import pandas as pd

# Cargar el primer archivo CSV
df_display_names = pd.read_csv('../data/input/contacts/contacts_without_email.csv')

# Cargar el segundo archivo CSV
df_donors = pd.read_csv('../data/input/contacts/SQ_Customer_Report.csv')

# Obtener los nombres de display del primer archivo
display_names = df_display_names['Display name as']

# Filtrar el segundo archivo basado en los nombres de display del primer archivo
filtered_donors = df_donors[df_donors['Donor'].isin(display_names)]



# Seleccionar solo las columnas 'Donor' y 'Email'
result = filtered_donors[['Donor', 'Email']]


# Filtrar filas donde 'Email' no es nulo
result_with_valid_email = result[(result['Email'].notna()) & (result['Email'] != '--')].copy()


# Mostrar el resultado
result_with_valid_email.rename(columns={
    'Donor': 'Display name as'
}, inplace=True)

if result_with_valid_email.empty:
    print("Contactos sincronizados")
else:
    # Guardar el resultado en un nuevo archivo CSV
    result_with_valid_email.to_csv('../data/output/contacts/emails_qb.csv', index=False)



