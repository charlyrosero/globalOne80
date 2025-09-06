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
        
        # Mostrar las columnas antes del merge para debug
        print(f"Columnas QuickBooks: {list(df_qbooks.columns)}")
        print(f"Columnas Salesforce: {list(df_salesforce.columns)}")
        
        # Normalizar nombres de columnas para que coincidan entre ambos archivos
        column_mapping_qbooks = {
            'Bill state': 'Mailing State/Province',
            'Bill street': 'Mailing Street', 
            'Bill country': 'Mailing Country'
        }
        
        for old_col, new_col in column_mapping_qbooks.items():
            if old_col in df_qbooks.columns:
                df_qbooks = df_qbooks.rename(columns={old_col: new_col})
                print(f"Renombrada columna '{old_col}' a '{new_col}' en QuickBooks")
        
        # Verificar si hay duplicados en Display name as y manejarlos
        qb_duplicates = df_qbooks['Display name as'].duplicated().sum()
        sf_duplicates = df_salesforce['Display name as'].duplicated().sum()
        
        if qb_duplicates > 0:
            print(f"ADVERTENCIA: {qb_duplicates} nombres duplicados en QuickBooks")
            df_qbooks = df_qbooks.drop_duplicates(subset=['Display name as'], keep='first')
            print("Duplicados eliminados de QuickBooks")
            
        if sf_duplicates > 0:
            print(f"ADVERTENCIA: {sf_duplicates} nombres duplicados en Salesforce")
            df_salesforce = df_salesforce.drop_duplicates(subset=['Display name as'], keep='first')
            print("Duplicados eliminados de Salesforce")
        
        # Realizar un full outer join usando "Display name as" como clave
        # Esto incluirá todos los registros de ambos archivos
        merged_df = pd.merge(
            df_qbooks, 
            df_salesforce, 
            on='Display name as', 
            how='outer',
            suffixes=('_qbooks', '_salesforce')
        )
        
        # Mostrar las columnas después del merge para debug
        print(f"Columnas después del merge: {list(merged_df.columns)}")
        
        # Determinar los nombres correctos de las columnas después del merge
        state_col_qbooks = None
        state_col_salesforce = None
        street_col_qbooks = None
        street_col_salesforce = None
        country_col_qbooks = None
        country_col_salesforce = None
        
        # Buscar columnas con sufijos
        for col in merged_df.columns:
            if 'Mailing State/Province' in col and '_qbooks' in col:
                state_col_qbooks = col
            elif 'Mailing State/Province' in col and '_salesforce' in col:
                state_col_salesforce = col
            elif 'Mailing Street' in col and '_qbooks' in col:
                street_col_qbooks = col
            elif 'Mailing Street' in col and '_salesforce' in col:
                street_col_salesforce = col
            elif 'Mailing Country' in col and '_qbooks' in col:
                country_col_qbooks = col
            elif 'Mailing Country' in col and '_salesforce' in col:
                country_col_salesforce = col
        
        # Si no se encontraron las columnas con sufijos, buscar las originales
        if state_col_qbooks is None and 'Mailing State/Province' in merged_df.columns:
            if 'Mailing State/Province' in df_qbooks.columns and 'Mailing State/Province' not in df_salesforce.columns:
                state_col_qbooks = 'Mailing State/Province'
            elif 'Mailing State/Province' in df_salesforce.columns and 'Mailing State/Province' not in df_qbooks.columns:
                state_col_salesforce = 'Mailing State/Province'
            else:
                state_col_qbooks = 'Mailing State/Province_qbooks'
                state_col_salesforce = 'Mailing State/Province_salesforce'
        
        if street_col_qbooks is None and 'Mailing Street' in merged_df.columns:
            if 'Mailing Street' in df_qbooks.columns and 'Mailing Street' not in df_salesforce.columns:
                street_col_qbooks = 'Mailing Street'
            elif 'Mailing Street' in df_salesforce.columns and 'Mailing Street' not in df_qbooks.columns:
                street_col_salesforce = 'Mailing Street'
            else:
                street_col_qbooks = 'Mailing Street_qbooks'
                street_col_salesforce = 'Mailing Street_salesforce'
                
        if country_col_qbooks is None and 'Mailing Country' in merged_df.columns:
            if 'Mailing Country' in df_qbooks.columns and 'Mailing Country' not in df_salesforce.columns:
                country_col_qbooks = 'Mailing Country'
            elif 'Mailing Country' in df_salesforce.columns and 'Mailing Country' not in df_qbooks.columns:
                country_col_salesforce = 'Mailing Country'
            else:
                country_col_qbooks = 'Mailing Country_qbooks'
                country_col_salesforce = 'Mailing Country_salesforce'
        
        print(f"Columnas encontradas:")
        print(f"  Estado QB: {state_col_qbooks}")
        print(f"  Estado SF: {state_col_salesforce}")
        print(f"  Dirección QB: {street_col_qbooks}")
        print(f"  Dirección SF: {street_col_salesforce}")
        print(f"  País QB: {country_col_qbooks}")
        print(f"  País SF: {country_col_salesforce}")
        
        # Crear columnas unificadas
        # Estado/Provincia
        if state_col_qbooks and state_col_salesforce and state_col_qbooks in merged_df.columns and state_col_salesforce in merged_df.columns:
            merged_df['Mailing State/Province_unified'] = merged_df[state_col_qbooks].fillna(
                merged_df[state_col_salesforce]
            )
        elif state_col_qbooks and state_col_qbooks in merged_df.columns:
            merged_df['Mailing State/Province_unified'] = merged_df[state_col_qbooks]
        elif state_col_salesforce and state_col_salesforce in merged_df.columns:
            merged_df['Mailing State/Province_unified'] = merged_df[state_col_salesforce]
        else:
            merged_df['Mailing State/Province_unified'] = pd.NA
            
        # Dirección
        if street_col_qbooks and street_col_salesforce and street_col_qbooks in merged_df.columns and street_col_salesforce in merged_df.columns:
            merged_df['Mailing Street_unified'] = merged_df[street_col_qbooks].fillna(
                merged_df[street_col_salesforce]
            )
        elif street_col_qbooks and street_col_qbooks in merged_df.columns:
            merged_df['Mailing Street_unified'] = merged_df[street_col_qbooks]
        elif street_col_salesforce and street_col_salesforce in merged_df.columns:
            merged_df['Mailing Street_unified'] = merged_df[street_col_salesforce]
        else:
            merged_df['Mailing Street_unified'] = pd.NA
            
        # País
        if country_col_qbooks and country_col_salesforce and country_col_qbooks in merged_df.columns and country_col_salesforce in merged_df.columns:
            merged_df['Mailing Country_unified'] = merged_df[country_col_qbooks].fillna(
                merged_df[country_col_salesforce]
            )
        elif country_col_qbooks and country_col_qbooks in merged_df.columns:
            merged_df['Mailing Country_unified'] = merged_df[country_col_qbooks]
        elif country_col_salesforce and country_col_salesforce in merged_df.columns:
            merged_df['Mailing Country_unified'] = merged_df[country_col_salesforce]
        else:
            merged_df['Mailing Country_unified'] = pd.NA
        
        # Reordenar columnas para mejor legibilidad
        columns_order = [
            'Display name as', 
            'Mailing State/Province_unified',
            'Mailing Street_unified',
            'Mailing Country_unified'
        ]
        
        # Agregar las columnas originales si existen
        if state_col_qbooks:
            columns_order.append(state_col_qbooks)
        if state_col_salesforce:
            columns_order.append(state_col_salesforce)
        if street_col_qbooks:
            columns_order.append(street_col_qbooks)
        if street_col_salesforce:
            columns_order.append(street_col_salesforce)
        if country_col_qbooks:
            columns_order.append(country_col_qbooks)
        if country_col_salesforce:
            columns_order.append(country_col_salesforce)
        
        # Agregar otras columnas si existen
        if 'Total Gifts' in merged_df.columns:
            columns_order.append('Total Gifts')
        if 'Bill city' in merged_df.columns:
            columns_order.append('Bill city')
        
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
        
        # Calcular estadísticas usando las columnas correctas
        if state_col_qbooks and state_col_salesforce and state_col_qbooks in result_df.columns and state_col_salesforce in result_df.columns:
            only_qbooks = len(result_df[result_df[state_col_salesforce].isna() & result_df[state_col_qbooks].notna()])
            only_salesforce = len(result_df[result_df[state_col_qbooks].isna() & result_df[state_col_salesforce].notna()])
            in_both = len(result_df[result_df[state_col_qbooks].notna() & result_df[state_col_salesforce].notna()])
            
            print(f"Registros solo en QuickBooks: {only_qbooks}")
            print(f"Registros solo en Salesforce: {only_salesforce}")
            print(f"Registros en ambos sistemas: {in_both}")
            
            # Mostrar algunos registros que están en ambos sistemas pero con diferentes estados
            conflicts = result_df[
                (result_df[state_col_qbooks].notna()) & 
                (result_df[state_col_salesforce].notna()) & 
                (result_df[state_col_qbooks] != result_df[state_col_salesforce])
            ]
            
            if len(conflicts) > 0:
                print(f"\nConflictos de ESTADO encontrados (diferencias entre QB y SF): {len(conflicts)}")
                print("Primeros 5 conflictos de estado:")
                display_cols = ['Display name as', state_col_qbooks, state_col_salesforce]
                print(conflicts[display_cols].head(5))
                
            # Mostrar conflictos de dirección si existen ambas columnas
            if street_col_qbooks and street_col_salesforce and street_col_qbooks in result_df.columns and street_col_salesforce in result_df.columns:
                street_conflicts = result_df[
                    (result_df[street_col_qbooks].notna()) & 
                    (result_df[street_col_salesforce].notna()) & 
                    (result_df[street_col_qbooks] != result_df[street_col_salesforce])
                ]
                
                if len(street_conflicts) > 0:
                    print(f"\nConflictos de DIRECCIÓN encontrados: {len(street_conflicts)}")
                    print("Primeros 3 conflictos de dirección:")
                    street_display_cols = ['Display name as', street_col_qbooks, street_col_salesforce]
                    print(street_conflicts[street_display_cols].head(3))
                    
            # Mostrar conflictos de país si existen ambas columnas
            if country_col_qbooks and country_col_salesforce and country_col_qbooks in result_df.columns and country_col_salesforce in result_df.columns:
                country_conflicts = result_df[
                    (result_df[country_col_qbooks].notna()) & 
                    (result_df[country_col_salesforce].notna()) & 
                    (result_df[country_col_qbooks] != result_df[country_col_salesforce])
                ]
                
                if len(country_conflicts) > 0:
                    print(f"\nConflictos de PAÍS encontrados: {len(country_conflicts)}")
                    print("Primeros 3 conflictos de país:")
                    country_display_cols = ['Display name as', country_col_qbooks, country_col_salesforce]
                    print(country_conflicts[country_display_cols].head(3))
        else:
            print("No se pudieron calcular estadísticas detalladas por columnas faltantes")
            print(f"Columnas disponibles: {list(result_df.columns)}")
        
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
