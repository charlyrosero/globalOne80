import pandas as pd

# Lee el primer archivo CSV
df1 = pd.read_csv('../data/gifts/Global One80_Sync Invoice Donor.csv')

# Lee el segundo archivo CSV
df2 = pd.read_csv('../data/gifts/Global One80_Sync SalesRecipt Donor.csv')

# Renombra las columnas del primer DataFrame
df1.rename(columns={'Date': 'fecha',  'Donor': 'donante'}, inplace=True)

# Renombra las columnas del segundo DataFrame
df2.rename(columns={'Sales receipt date': 'fecha',  'Donor': 'donante'}, inplace=True)


# Concatena ambos DataFrames
df_concat = pd.concat([df1, df2])


# Convierte la columna 'fecha' a formato de fecha
df_concat['fecha'] = pd.to_datetime(df_concat['fecha'])

# Ordena el DataFrame por fecha en orden descendente
df_concat = df_concat.sort_values(by='fecha', ascending=False)

# Elimina duplicados basados en la columna 'donante', manteniendo la primera ocurrencia (la más reciente)
df_final = df_concat.drop_duplicates(subset='donante', keep='first')

df_concat.drop(columns="Amount", inplace=True)

df_final.to_csv('../data/output/resultado.csv', index=False, columns=['fecha', 'donante'], header=['Last Gift Date', 'Display name as'])

print(df_final)