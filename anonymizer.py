# Script para anonimizar los datos(nombres) del dataset dado.
# Autor: Abdullah Sultan
# Código licenciado bajo GPLv3, se ha proporcionado una copia de la licencia en el repositorio

import pandas as pd
from faker import Faker
import os

# --- 1. CONFIGURACIÓN ---
ARCHIVO_EXCEL_ORIGINAL = 'SaludMental.xls'
ARCHIVO_EXCEL_ANONIMIZADO = 'SaludMental_anonimizado.xlsx'

# Inicializar Faker para generar datos realistas en español
fake = Faker('es_ES')

# --- 2. FUNCIÓN PRINCIPAL DE ANONIMIZACIÓN ---
def anonimizar_nombres(ruta_entrada, ruta_salida):
    """
    Lee un archivo Excel, sustituye consistentemente los nombres de los pacientes 
    teniendo en cuenta su género, y guarda el resultado en un nuevo archivo Excel.
    """
    if not os.path.exists(ruta_entrada):
        print(f"Error: El archivo de entrada '{ruta_entrada}' no fue encontrado.")
        return

    print(f"Leyendo datos desde '{ruta_entrada}'...")
    try:
        df = pd.read_excel(ruta_entrada)
    except ImportError:
        print("Error: La librería 'xlrd' es necesaria para leer archivos .xls.")
        print("Por favor, instálala ejecutando: pip install xlrd")
        return
    except Exception as e:
        print(f"Ocurrió un error al leer el archivo: {e}")
        return

    print("Datos cargados. Iniciando el proceso de anonimización de nombres...")

    # Crear un mapa para asegurar que cada paciente real siempre reciba el mismo nombre falso.
    # La clave será 'CIP SNS Recodificado'.
    mapa_nombres_pacientes = {}

    # Para ser eficientes, primero agrupamos por paciente para determinar el género una sola vez.
    pacientes_unicos = df[['CIP SNS Recodificado', 'Sexo']].drop_duplicates(subset=['CIP SNS Recodificado'])

    for indice, paciente in pacientes_unicos.iterrows():
        id_original = paciente['CIP SNS Recodificado']
        sexo_paciente = paciente['Sexo']

        if pd.notna(id_original):
            # Generar un nombre basado en el género
            if sexo_paciente == 1:  # 1 = Varón
                nombre_falso = fake.name_male()
            elif sexo_paciente == 2:  # 2 = Mujer
                nombre_falso = fake.name_female()
            else:  # Para 'Indeterminado' o 'No especificado'
                nombre_falso = fake.name()
            
            mapa_nombres_pacientes[id_original] = nombre_falso

    print(f"Se ha creado un mapa de nombres anonimizados y consistentes para {len(mapa_nombres_pacientes)} pacientes únicos.")

    # Aplicar el mapeo para crear la nueva columna 'nombre_anonimizado'
    df['nombre_anonimizado'] = df['CIP SNS Recodificado'].map(mapa_nombres_pacientes)

    # Eliminar la columna original 'Nombre'
    df_anonimizado = df.drop(columns=['Nombre'])
    print("La columna original 'Nombre' ha sido reemplazada por 'nombre_anonimizado'.")

    # Reordenar las columnas para poner el nuevo nombre al principio (opcional, pero más limpio)
    columnas = list(df_anonimizado.columns)
    columnas.insert(0, columnas.pop(columnas.index('nombre_anonimizado')))
    df_anonimizado = df_anonimizado[columnas]

    # Guardar el DataFrame anonimizado en un nuevo archivo Excel
    try:
        df_anonimizado.to_excel(ruta_salida, index=False, engine='openpyxl')
        print(f"Proceso completado. Los datos con nombres anonimizados han sido guardados en '{ruta_salida}'")
    except Exception as e:
        print(f"Error al guardar el archivo Excel: {e}")

# --- 3. EJECUTAR EL SCRIPT ---
if __name__ == "__main__":
    anonimizar_nombres(ARCHIVO_EXCEL_ORIGINAL, ARCHIVO_EXCEL_ANONIMIZADO)
