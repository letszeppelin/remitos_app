import pdfplumber
import pandas as pd
import re
import os
from tkinter import Tk
from tkinter.filedialog import askopenfilenames

Tk().withdraw()

# Seleccionar pdfs
pdf_paths = askopenfilenames(
    title="Select PDF files",
    filetypes=[("PDF Files", "*.pdf")]
)

if not pdf_paths:
    print("No files selected, exiting.")
    exit(1)

all_rows = []  # extraer remitos de los PDFs

for pdf_path in pdf_paths:
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}, skipping.")
        continue

    # Extraer todo el texto del pdf
    with pdfplumber.open(pdf_path) as pdf:
        full_text = ""
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text += text + "\n"

    # dividir en lineas
    lines = full_text.splitlines()

    # extraer remites en bloques
    blocks = []
    current_block = []
    collecting = False

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Inicio de bloques empieza con "Nro. Remito"
        if "Nro. Remito" in line:
            collecting = True
            current_block = []

        if collecting:
            current_block.append(line)

        # Fin del bloque tiene linea con "Despachante:"
        if collecting and "Despachante:" in line:
            blocks.append(current_block)
            collecting = False

    # --- Extraer campos de cada bloque ---
    for block in blocks:
        data = {}
        text = " ".join(block)  # unir lineas para busquedas regex


        # Nro. Remito
        m = re.search(r"Nro\. Remito (\d{2},\d{3})", text)
        if m:
            data["Nro. Remito"] = float(m.group(1).replace(',', ''))

        # Fecha
        m = re.search(r"Fecha (\d{2}/\d{2}/\d{4})", text)
        if m:
            data["Fecha"] = m.group(1)

        # Pieza
        m = re.search(r"Cliente \d+ (.+?)(?= Obra| Hormigón | Planta)", text)
        if m:
            data["Pieza"] = m.group(1).strip()

        # Hormigón
        m = re.search(r"Hormigón (\w+)", text)
        if m:
            data["Hormigon"] = m.group(1)

        # M3
        m = re.search(r"M3 del R (\d+\.\d+)", text)
        if m:
            data["M3"] = float(m.group(1).replace(',', ''))

        # Relac agua/cemento
        line = next((l for l in block if l.startswith("M3")), None)
        if line:
            parts = line.split()
            if len(parts) >= 7:
                data["Relacion A/C"] = float(parts[6].replace(',', ''))
        
        # Cemento Tipo
        line = next((l for l in block if l.startswith("PIEDRA 5TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 11:
                if parts[8].replace('.', '').replace(',', '').isdigit():
                    data["Cemento Tipo"] = parts[7]
                else:
                    data["Cemento Tipo"] = parts[7] + ' ' + parts[8]
            if len(parts) <= 10:
                if parts[6].replace('.', '').replace(',', '').isdigit():
                    data["Cemento Tipo"] = parts[5]
                else:
                    data["Cemento Tipo"] = parts[5] + ' ' + parts[6]
        
        # Cemento m3
        line = next((l for l in block if l.startswith("PIEDRA 5TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 11:
                if parts[8].replace('.', '').replace(',', '').isdigit():
                    data["Cemento m3"] = float(parts[8].replace(',', ''))
                else:
                    data["Cemento m3"] = float(parts[9].replace(',', ''))
            if len(parts) <= 10:
                if parts[6].replace('.', '').replace(',', '').isdigit():
                    data["Cemento m3"] = float(parts[6].replace(',', ''))
                else:
                    data["Cemento m3"] = float(parts[7].replace(',', ''))
        
        # Cemento teorico
        line = next((l for l in block if l.startswith("PIEDRA 5TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 11:
                if parts[8].replace('.', '').replace(',', '').isdigit():
                    data["Cemento teorico"] = float(parts[9].replace(',', ''))
                else:
                    data["Cemento teorico"] = float(parts[10].replace(',', ''))
            if len(parts) <= 10:
                if parts[6].replace('.', '').replace(',', '').isdigit():
                    data["Cemento teorico"] = float(parts[7].replace(',', ''))
                else:
                    data["Cemento teorico"] = float(parts[8].replace(',', ''))
        
        # Cemento real
        line = next((l for l in block if l.startswith("PIEDRA 5TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 11:
                if parts[8].replace('.', '').replace(',', '').isdigit():
                    data["Cemento real"] = float(parts[10].replace(',', ''))
                else:
                    data["Cemento real"] = float(parts[11].replace(',', ''))
            if len(parts) <= 10:
                if parts[6].replace('.', '').replace(',', '').isdigit():
                    data["Cemento real"] = float(parts[8].replace(',', ''))
                else:
                    data["Cemento real"] = float(parts[9].replace(',', ''))
        
        #Piedra 5ta m3
        line = next((l for l in block if l.startswith("PIEDRA 5TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 11:
                data["Piedra 5ta m3"] = float(parts[2].replace(',', ''))

        # Piedra 5ta Teorico
        line = next((l for l in block if l.startswith("PIEDRA 5TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 11:
                data["Piedra 5ta teorico"] = float(parts[3].replace(',', ''))
        
        # Piedra 5ta real
        line = next((l for l in block if l.startswith("PIEDRA 5TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 11:
                data["Piedra 5ta real"] = float(parts[4].replace(',', ''))
        
        # Piedra 5ta humedad 1
        line = next((l for l in block if l.startswith("PIEDRA 5TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 11:
                data["Piedra 5ta humedad 1"] = float(parts[5].replace(',', ''))
        
        # Piedra 5ta humedad 2
        line = next((l for l in block if l.startswith("PIEDRA 5TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 11:
                data["Piedra 5ta humedad 2"] = float(parts[6].replace(',', ''))

        # Piedra 6ta m3
        line = next((l for l in block if l.startswith("PIEDRA 6TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 7:
                data["Piedra 6ta m3"] = float(parts[2].replace(',', ''))
        
        # Piedra 6ta teorico
        line = next((l for l in block if l.startswith("PIEDRA 6TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 7:
                data["Piedra 6ta teorico"] = float(parts[3].replace(',', ''))
        
        # Piedra 6ta real
        line = next((l for l in block if l.startswith("PIEDRA 6TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 7:
                data["Piedra 6ta real"] = float(parts[4].replace(',', ''))

        # Piedra 6ta humedad 1
        line = next((l for l in block if l.startswith("PIEDRA 6TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 7:
                data["Piedra 6ta humedad 1"] = float(parts[5].replace(',', ''))
        
        # Piedra 6ta humedad 2
        line = next((l for l in block if l.startswith("PIEDRA 6TA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 7:
                data["Piedra 6ta humedad 2"] = float(parts[6].replace(',', ''))
        
        # Arena m3
        line = next((l for l in block if l.startswith("ARENA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 6:
                data["Arena m3"] = float(parts[1].replace(',', ''))

        # Arena teorico
        line = next((l for l in block if l.startswith("ARENA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 6:
                data["Arena teorico"] = float(parts[2].replace(',', ''))

        # Arena real
        line = next((l for l in block if l.startswith("ARENA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 6:
                data["Arena real"] = float(parts[3].replace(',', ''))

        # Arena humedad 1
        line = next((l for l in block if l.startswith("ARENA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 6:
                data["Arena humedad 1"] = float(parts[4].replace(',', ''))

        # Arena humedad 2
        line = next((l for l in block if l.startswith("ARENA")), None)
        if line:
            parts = line.split()
            if len(parts) >= 6:
                data["Arena humedad 2"] = float(parts[5].replace(',', ''))
        
        # Agua m3
        line = next((l for l in block if l.startswith("AG1")), None)
        if line:
            parts = line.split()
            if len(parts) >= 4:
                data["Agua m3"] = float(parts[1].replace(',', ''))
        
        # Agua teorico
        line = next((l for l in block if l.startswith("AG1")), None)
        if line:
            parts = line.split()
            if len(parts) >= 4:
                data["Agua teorico"] = float(parts[2].replace(',', ''))

        # Agua real
        line = next((l for l in block if l.startswith("AG1")), None)
        if line:
            parts = line.split()
            if len(parts) >= 4:
                if parts[3].replace('.', '').replace(',', '').isdigit():
                    data["Agua real"] = float(parts[3].replace(',', ''))
                else:
                    data["Agua real"] = 0.0  # valor por defecto si no es numero

        # Agua agregada
        m = re.search(r"Agregó Agua: ([\d,]+)", text)
        if m:
            data["Agua agregada"] = float(m.group(1).replace(',', ''))
        
        # mas campos si es necesario...
        all_rows.append(data)

    print(f"Processed {os.path.basename(pdf_path)}")

# Guardar todo en un excel
df = pd.DataFrame(all_rows)
output_name = "combined_remitos.xlsx"
df.to_excel(output_name, index=False)
print(f"All PDFs processed. Data exported to {output_name}")
