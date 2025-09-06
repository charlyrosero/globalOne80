# Unificador de Contactos

## Descripción
Script en Python que unifica los archivos `contacts_qbooks.csv` y `contacts_salesforce.csv` usando el campo "Display name as" como clave de unión.

## Archivos procesados
- **QuickBooks**: `/data/input/states/contacts_qbooks.csv` (1,175 registros)
- **Salesforce**: `/data/input/states/contacts_salesforce.csv` (996 registros)

## Resultados de la unificación

### Estadísticas:
- **Total registros unificados**: 1,176
- **Registros solo en QuickBooks**: 481
- **Registros solo en Salesforce**: 19  
- **Registros en ambos sistemas**: 256
- **Conflictos encontrados**: 108 (registros con diferentes estados entre QB y SF)

### Estructura del archivo resultante:
- `Display name as`: Nombre del contacto (clave de unión)
- `Mailing State/Province_unified`: Estado/provincia unificado (prioriza QB, usa SF si QB está vacío)
- `Mailing State/Province_qbooks`: Estado/provincia desde QuickBooks
- `Mailing State/Province_salesforce`: Estado/provincia desde Salesforce
- `Total Gifts`: Total de donaciones (solo desde Salesforce)

## Archivo generado:
`/data/input/states/contacts_unified_[timestamp].csv`

## Notas técnicas:
1. **Normalización de columnas**: Se renombró 'Bill state' de QuickBooks a 'Mailing State/Province' para consistencia
2. **Manejo de duplicados**: Se eliminaron duplicados basados en "Display name as"
3. **Tipo de unión**: Full outer join para incluir todos los registros de ambos sistemas
4. **Priorización**: Los datos de QuickBooks tienen prioridad en la columna unificada

## Conflictos identificados:
Se encontraron 108 registros donde el mismo contacto tiene diferentes estados/provincias en QuickBooks vs Salesforce. Estos casos requieren revisión manual.

## Uso del script:
```bash
cd /Users/charly.rosero/Apps/Global80One
source .env/bin/activate
python src/unify_contacts.py
```
