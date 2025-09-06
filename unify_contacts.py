#!/usr/bin/env python3
"""
Script para unificar los archivos contacts_qbooks.csv y contacts_salesforce.csv
usando el campo "Display name as" como clave de unión.
"""

import pandas as pd
import os
from datetime import datetime

def unify_contacts():
    """
    Une los archivos contacts_qbooks.csv y contacts_salesforce.csv
    usando "Display name as" como clave de unión.
    """
    
    # Rutas de los archivos de entrada
    qbooks_file = "/Users/charly.rosero/Apps/Global80One/data/input/states/contacts_qbooks.csv"
    salesforce_file = "/Users/charly.rosero/Apps/Global80One/data/input/states/contacts_salesforce.csv"
    
    # Ruta del archivo de salida
    output_dir = "/Users/charly.rosero/Apps/Global80One/data/input/states"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(output_dir, f"contacts_unified_{timestamp}.csv")
    
    try:
        # Leer los archivos CSV
        print("Leyendo archivos...")
        df_qbooks = pd.read_csv(qbooks_file)
        df_salesforce = pd.read_csv(salesforce_file)
        
        print(f"QuickBooks: {len(df_qbooks)} registros")
        print(f"Salesforce: {len(df_salesforce)} registros")
        
        # Limpiar espacios en blanco en los nombres para mejor matching
        df_qbooks['Display name as'] = df_qbooks['Display name as'].str.strip()
        df_salesforce['Display name as'] = df_salesforce['Display name as'].str.strip()
        
        # Realizar un full outer join usando "Display name as" como clave
        # Esto incluirá todos los registros de ambos archivos
        merged_df = pd.merge(
            df_qbooks, 
            df_salesforce, 
            on='Display name as', 
            how='outer',
            suffixes=('_qbooks', '_salesforce')
        )
        
        # Crear columna unificada de estado/provincia
        # Priorizar datos de QuickBooks, usar Salesforce si QB está vacío
        merged_df['Mailing State/Province_unified'] = merged_df['Mailing State/Province_qbooks'].fillna(
            merged_df['Mailing State/Province_salesforce']
        )
        
        # Reordenar columnas para mejor legibilidad
        columns_order = [
            'Display name as',
            'Mailing State/Province_unified',
            'Mailing State/Province_qbooks',
            'Mailing State/Province_salesforce'
        ]
        
        # Agregar la columna Total Gifts si existe
        if 'Total Gifts' in merged_df.columns:
            columns_order.append('Total Gifts')
        
        # Filtrar solo las columnas que existen
        existing_columns = [col for col in columns_order if col in merged_df.columns]
        result_df = merged_df[existing_columns]
        
        # Ordenar por nombre para mejor organización
        result_df = result_df.sort_values('Display name as')
        
        # Guardar el archivo unificado
        result_df.to_csv(output_file, index=False)
        
        # Mostrar estadísticas
        print(f"\n=== ESTADÍSTICAS DE UNIFICACIÓN ===")
        print(f"Total registros unificados: {len(result_df)}")
        print(f"Registros solo en QuickBooks: {len(result_df[result_df['Mailing State/Province_salesforce'].isna()])}")
        print(f"Registros solo en Salesforce: {len(result_df[result_df['Mailing State/Province_qbooks'].isna()])}")
        print(f"Registros en ambos sistemas: {len(result_df.dropna(subset=['Mailing State/Province_qbooks', 'Mailing State/Province_salesforce']))}")
        
        # Mostrar algunos registros que están en ambos sistemas pero con diferentes estados
        conflicts = result_df[
            (result_df['Mailing State/Province_qbooks'].notna()) & 
            (result_df['Mailing State/Province_salesforce'].notna()) & 
            (result_df['Mailing State/Province_qbooks'] != result_df['Mailing State/Province_salesforce'])
        ]
        
        if len(conflicts) > 0:
            print(f"\nConflictos encontrados (diferencias entre QB y SF): {len(conflicts)}")
            print("Primeros 10 conflictos:")
            print(conflicts[['Display name as', 'Mailing State/Province_qbooks', 'Mailing State/Province_salesforce']].head(10))
        
        print(f"\nArchivo guardado en: {output_file}")
        
        return result_df
        
    except FileNotFoundError as e:
        print(f"Error: No se pudo encontrar el archivo: {e}")
        return None
    except Exception as e:
        print(f"Error inesperado: {e}")
        return None

def main():
    """Función principal"""
    print("=== UNIFICADOR DE CONTACTOS ===")
    print("Unificando contacts_qbooks.csv y contacts_salesforce.csv...\n")
    
    result = unify_contacts()
    
    if result is not None:
        print("\n¡Unificación completada exitosamente!")
    else:
        print("\nError en la unificación.")

if __name__ == "__main__":
    main()
