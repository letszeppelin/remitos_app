import pdfplumber
from tkinter import Tk
from tkinter.filedialog import askopenfilenames
import os

Tk().withdraw()

# Select PDFs
pdf_paths = askopenfilenames(
    title="Select PDF files",
    filetypes=[("PDF Files", "*.pdf")]
)

if not pdf_paths:
    print("No files selected, exiting.")
    exit(1)

for pdf_path in pdf_paths:
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}, skipping.")
        continue

    # Extract text from PDF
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
            continue  # skip empty lines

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

    # Print blocks for inspection
    print(f"\n=== PDF: {os.path.basename(pdf_path)} ===")
    print(f"Found {len(blocks)} Remito blocks\n")

    for idx, block in enumerate(blocks, start=1):
        print(f"\n--- BLOCK {idx} ---")
        for b_line in block:
            print(b_line)
        print("\n--- END OF BLOCK ---\n")
        input("Press Enter to see the next block...")
