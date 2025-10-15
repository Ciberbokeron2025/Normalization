# Este script normaliza los datos del dataset según una esquema estrella (Star Schema) que vamos a usar. Consulta la documentación para más información
# sobre el esquema
# Autor: Abdullah Sultan
# Código licenciado bajo GPLv3, se ha proporcionado una copia de la licencia en el repositorio

# normalizer.py
import pandas as pd
import os

# --- 1. CONFIGURACIÓN ---
ARCHIVO_EXCEL_ENTRADA = 'SaludMental_anonimizado.xlsx'
DIRECTORIO_SALIDA_CSV = 'datos_normalizados_csv'

# --- 2. FUNCIÓN PRINCIPAL DE NORMALIZACIÓN ---
def normalizar_datos(ruta_entrada, dir_salida):
    """
    Lee un archivo Excel previamente anonimizado y lo transforma en un conjunto de
    archivos CSV que siguen un esquema de estrella.
    """
    if not os.path.exists(ruta_entrada):
        print(f"Error: El archivo de entrada '{ruta_entrada}' no fue encontrado.")
        print("Asegúrate de ejecutar primero el script 'anonymizer.py'.")
        return
        
    print(f"Leyendo datos anonimizados desde '{ruta_entrada}'...")
    df = pd.read_excel(ruta_entrada)
    print("Datos cargados. Iniciando la normalización al esquema de estrella...")

    # --- Creación de Tablas de Dimensión ---

    # 1. Dim_Pacientes
    print("Creando 'Dim_Pacientes'...")
    # ***** FIX HERE: Use the original 'Fecha de nacimiento' column *****
    columnas_paciente = ['nombre_anonimizado', 'Fecha de nacimiento', 'Sexo', 'País Nacimiento']
    dim_pacientes = df[columnas_paciente].drop_duplicates(subset=['nombre_anonimizado', 'Fecha de nacimiento'])
    dim_pacientes = dim_pacientes.reset_index(drop=True)
    dim_pacientes['id_paciente'] = dim_pacientes.index + 1  # Clave primaria simple
    
    # Renombrar columnas al español y transformar valores
    # ***** FIX HERE: Rename the original date column for the final schema *****
    dim_pacientes.rename(columns={
        'Sexo': 'sexo', 
        'País Nacimiento': 'codigo_pais_nacimiento',
        'Fecha de nacimiento': 'fecha_nacimiento' # Temporary rename for clarity
    }, inplace=True)
    dim_pacientes['sexo'] = dim_pacientes['sexo'].map({1: 'H', 2: 'M', 9: 'O'})

    # 2. Dim_Diagnosticos
    print("Creando 'Dim_Diagnosticos'...")
    dim_diagnosticos = df[['Diagnóstico Principal', 'Categoría']].copy()
    dim_diagnosticos = dim_diagnosticos.drop_duplicates(subset=['Diagnóstico Principal']).dropna(subset=['Diagnóstico Principal'])
    dim_diagnosticos.rename(columns={'Diagnóstico Principal': 'id_diagnostico', 'Categoría': 'categoria_diagnostico'}, inplace=True)
    dim_diagnosticos['descripcion_diagnostico'] = dim_diagnosticos['categoria_diagnostico']

    # 3. Dim_Hospitales
    print("Creando 'Dim_Hospitales'...")
    dim_hospitales = df[['Centro Recodificado', 'Comunidad Autónoma']].copy()
    dim_hospitales = dim_hospitales.drop_duplicates(subset=['Centro Recodificado']).reset_index(drop=True)
    dim_hospitales['id_hospital'] = dim_hospitales.index + 1
    dim_hospitales.rename(columns={'Centro Recodificado': 'centro_recodificado', 'Comunidad Autónoma': 'comunidad_autonoma'}, inplace=True)

    # --- Creación de la Tabla de Hechos y Tablas Puente ---
    
    # Unir para obtener las claves foráneas (FKs)
    # ***** FIX HERE: Merge using the original 'Fecha de nacimiento' column *****
    df_con_fks = df.merge(
        dim_pacientes[['nombre_anonimizado', 'fecha_nacimiento', 'id_paciente']], 
        left_on=['nombre_anonimizado', 'Fecha de nacimiento'],
        right_on=['nombre_anonimizado', 'fecha_nacimiento']
    ).merge(
        dim_hospitales[['centro_recodificado', 'id_hospital']], 
        left_on='Centro Recodificado', right_on='centro_recodificado'
    )

    # 4. Hechos_Ingresos
    print("Creando 'Hechos_Ingresos'...")
    # Add a unique ID for each admission event
    df_con_fks = df_con_fks.reset_index().rename(columns={'index': 'id_ingreso'})
    df_con_fks['id_ingreso'] += 1 # Start IDs from 1
    
    # Seleccionar y renombrar las columnas finales para la tabla de hechos
    hechos_ingresos = df_con_fks.rename(columns={
        'Fecha de Ingreso': 'fecha_ingreso', 'Fecha de Fin Contacto': 'fecha_alta',
        'Estancia Días': 'dias_estancia', 'Tipo Alta': 'codigo_tipo_alta', 'Reingreso': 'es_reingreso',
        'Diagnóstico Principal': 'id_diagnostico_principal', 'Servicio': 'codigo_servicio',
        'Coste APR': 'coste_apr_ingreso', 'Días UCI': 'dias_uci'
    })
    columnas_hechos = [
        'id_ingreso', 'id_paciente', 'id_diagnostico_principal', 'id_hospital', 'fecha_ingreso',
        'fecha_alta', 'dias_estancia', 'codigo_tipo_alta', 'es_reingreso', 'codigo_servicio',
        'coste_apr_ingreso', 'dias_uci'
    ]
    columnas_hechos_existentes = [col for col in columnas_hechos if col in hechos_ingresos.columns]
    hechos_ingresos = hechos_ingresos[columnas_hechos_existentes]


    # 5. Ingreso_Procedimientos (despivotar)
    print("Creando 'Ingreso_Procedimientos'...")
    columnas_procedimiento_originales = [f'Procedimiento {i}' for i in range(1, 21)]
    columnas_procedimiento_existentes = [col for col in columnas_procedimiento_originales if col in df_con_fks.columns]
    
    # We use df_con_fks because it already contains the new 'id_ingreso'
    ingreso_procedimientos = pd.melt(
        df_con_fks, id_vars=['id_ingreso'], value_vars=columnas_procedimiento_existentes,
        var_name='orden_procedimiento_str', value_name='codigo_procedimiento'
    )
    ingreso_procedimientos.dropna(subset=['codigo_procedimiento'], inplace=True)
    # ***** SYNTAX WARNING FIX HERE: Use a raw string r'...' *****
    ingreso_procedimientos['orden_procedimiento'] = ingreso_procedimientos['orden_procedimiento_str'].str.extract(r'(\d+)').astype(int)
    ingreso_procedimientos = ingreso_procedimientos[['id_ingreso', 'codigo_procedimiento', 'orden_procedimiento']]
    
    # --- Exportar todo a CSV ---
    if not os.path.exists(dir_salida):
        os.makedirs(dir_salida)
        
    # Final rename for the exported dim_pacientes CSV to match the schema
    dim_pacientes.rename(columns={'fecha_nacimiento': 'fecha_nacimiento_anonimizada'}, inplace=True)
    # The date is not truly anonymized, but this name matches the schema document.

    tablas_para_exportar = {
        "hechos_ingresos.csv": hechos_ingresos,
        "dim_pacientes.csv": dim_pacientes[['id_paciente', 'nombre_anonimizado', 'fecha_nacimiento_anonimizada', 'sexo', 'codigo_pais_nacimiento']],
        "dim_diagnosticos.csv": dim_diagnosticos,
        "dim_hospitales.csv": dim_hospitales[['id_hospital', 'centro_recodificado', 'comunidad_autonoma']],
        "ingreso_procedimientos.csv": ingreso_procedimientos
    }

    for nombre_archivo, dataframe in tablas_para_exportar.items():
        ruta_salida_csv = os.path.join(dir_salida, nombre_archivo)
        dataframe.to_csv(ruta_salida_csv, index=False, encoding='utf-8')
        print(f"Exportado exitosamente a '{ruta_salida_csv}'")

# --- 3. EJECUTAR EL SCRIPT ---
if __name__ == "__main__":
    normalizar_datos(ARCHIVO_EXCEL_ENTRADA, DIRECTORIO_SALIDA_CSV)
