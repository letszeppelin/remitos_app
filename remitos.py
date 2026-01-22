import pdfplumber
import pandas as pd
import re
import os
from tkinter import Tk
from tkinter.filedialog import askopenfilenames

Tk().withdraw()

# Select PDFs
pdf_paths = askopenfilenames(
    title="Select PDF files",
    filetypes=[("PDF Files", "*.pdf")]
)

if not pdf_paths:
    print("No files selected, exiting.")
    exit(1)

all_rows = []  # Collect all Remitos from all PDFs

for pdf_path in pdf_paths:
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}, skipping.")
        continue

    # Extract all text from the PDF
    with pdfplumber.open(pdf_path) as pdf:
        full_text = ""
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text += text + "\n"

    # Split into lines
    lines = full_text.splitlines()

    # Collect Remito blocks
    blocks = []
    current_block = []
    collecting = False

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Start of a block: line contains "Nro. Remito"
        if "Nro. Remito" in line:
            collecting = True
            current_block = []

        if collecting:
            current_block.append(line)

        # End of a block: line contains "Despachante:"
        if collecting and "Despachante:" in line:
            blocks.append(current_block)
            collecting = False

    # --- Extract fields manually from each block ---
    for block in blocks:
        data = {}
        text = " ".join(block)  # join block into one string for regex

        # Example manual extractions:

        # 1. Nro. Remito
        m = re.search(r"Nro\. Remito (\d{2},\d{3})", text)
        if m:
            data["Remito"] = m.group(1)

        # 2. Fecha
        m = re.search(r"Fecha (\d{2}/\d{2}/\d{4})", text)
        if m:
            data["Fecha"] = m.group(1)

        # 3. Hormigón
        m = re.search(r"Hormigón (\w+)", text)
        if m:
            data["Hormigon"] = m.group(1)

        # 4. M3
        m = re.search(r"M3 del R (\d+\.\d+)", text)
        if m:
            data["M3"] = float(m.group(1))

        # 5. Fourth number after ARENA
        arena_line = next((l for l in block if l.startswith("ARENA")), None)
        if arena_line:
            parts = arena_line.split()
            if len(parts) >= 4:
                data["Arena_4th"] = float(parts[3])

        # 6. AG1
        m = re.search(r"AG1 (\d+\.\d+)", text)
        if m:
            data["AG1"] = float(m.group(1))

        # 7. AD1
        m = re.search(r"AD1\s+(\d+\.\d+)", text)
        if m:
            data["AD1"] = float(m.group(1))

        # 8. Despachante
        m = re.search(r"Despachante:\s*(\w+)", text)
        if m:
            data["Despachante"] = m.group(1)

        # Add more fields manually here if needed
        all_rows.append(data)

# Save all data from all PDFs in a single Excel
df = pd.DataFrame(all_rows)
output_name = "combined_remitos.xlsx"
df.to_excel(output_name, index=False)
print(f"All PDFs processed. Data exported to {output_name}")
