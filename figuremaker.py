# Para hacer una diagrama de nuestra esquema
# License GPLv3
import matplotlib.pyplot as plt

# Define table attributes and data types
tables = {
    "Hechos_Ingresos": {
        "id_ingreso": "NUMBER (PK)",
        "id_paciente": "NUMBER (FK)",
        "id_diagnostico_principal": "VARCHAR2(10) (FK)",
        "id_hospital": "NUMBER (FK)",
        "fecha_ingreso": "DATE",
        "fecha_alta": "DATE",
        "dias_estancia": "NUMBER",
        "coste_apr_ingreso": "NUMBER",
        "dias_uci": "NUMBER"
    },
    "Dim_Pacientes": {
        "id_paciente": "NUMBER (PK)",
        "nombre_anonimizado": "VARCHAR2(100)",
        "fecha_nacimiento_anonimizada": "DATE",
        "sexo": "CHAR(1)"
    },
    "Dim_Diagnosticos": {
        "id_diagnostico": "VARCHAR2(10) (PK)",
        "descripcion_diagnostico": "VARCHAR2(255)",
        "categoria_diagnostico": "VARCHAR2(255)"
    },
    "Dim_Hospitales": {
        "id_hospital": "NUMBER (PK)",
        "centro_recodificado": "NUMBER",
        "comunidad_autonoma": "VARCHAR2(100)"
    },
    "Ingreso_Procedimientos": {
        "id_ingreso": "NUMBER (FK)",
        "codigo_procedimiento": "VARCHAR2(20)",
        "orden_procedimiento": "NUMBER"
    }
}

# Relationships and labels
relationships = [
    ("Hechos_Ingresos", "Dim_Pacientes", "id_paciente"),
    ("Hechos_Ingresos", "Dim_Diagnosticos", "id_diagnostico_principal → id_diagnostico"),
    ("Hechos_Ingresos", "Dim_Hospitales", "id_hospital"),
    ("Ingreso_Procedimientos", "Hechos_Ingresos", "id_ingreso")
]

# Fixed layout positions
positions = {
    "Hechos_Ingresos": (0, 0),
    "Dim_Pacientes": (-4, 4),
    "Dim_Diagnosticos": (0, 5.5),
    "Dim_Hospitales": (4, 4),
    "Ingreso_Procedimientos": (0, -5)
}

# Start figure
plt.figure(figsize=(18, 12))
bbox_props = dict(boxstyle="round,pad=0.5", fc="lightblue", ec="black", lw=1)

# Draw tables as rectangles
for table, (x, y) in positions.items():
    attributes = tables[table]
    text = f"{table}\n" + "\n".join([f"{col}: {typ}" for col, typ in attributes.items()])
    plt.text(x, y, text,
             ha='center', va='center',
             fontsize=8, fontfamily='monospace',
             bbox=bbox_props)

# Draw arrows between nodes
for src, dst, label in relationships:
    x1, y1 = positions[src]
    x2, y2 = positions[dst]
    plt.annotate("",
                 xy=(x2, y2), xycoords='data',
                 xytext=(x1, y1), textcoords='data',
                 arrowprops=dict(arrowstyle="-|>", color='gray', lw=2),
                 )
    # Add label to arrow
    mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
    plt.text(mid_x, mid_y + 0.6, label, fontsize=8, color='darkred',
             ha='center', fontfamily='monospace')

# Set title and adjust axes
plt.title("Diagrama E/R Detallado - Nodos Rectangulares", fontsize=16)
plt.axis('off')

# 📌 Manually expand the limits so nothing is cropped
plt.xlim(-6, 6)
plt.ylim(-6.5, 6.5)

# Save output
plt.savefig("modelo_estrella_rectangular.png", dpi=300)

