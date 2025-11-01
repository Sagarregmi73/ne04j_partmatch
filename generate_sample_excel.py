"""
Generate Excel file with YOUR 7 parts in the correct format for upload

Your parts included:
- LB-001, LB-002, LB-003, LB-004, LB-005
- NT-210
- SC-048

Run this script: python generate_sample_excel.py
Output: your_parts_data.xlsx
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

# Create workbook
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Parts Data"

# Row 1: Headers (display only - descriptive)
headers = [
    "Input Part Number",
    "Input Material", "Input Diameter", "Input Hardness", "Input Finish", "Input Shape",
    "Input Coating", "Input Layer", "Input Treatment",
    "Output Part Number",
    "Output Material", "Output Diameter", "Output Hardness", "Output Finish", "Output Shape",
    "Output Coating", "Output Layer", "Output Treatment",
    "Match Type"
]
ws.append(headers)

# Style header row
header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF")
for cell in ws[1]:
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")

# Row 2: Labels (REQUIRED - exact lowercase names for parser)
labels = [
    "input_partnumber",
    "input_material", "input_diameter", "input_hardness", "input_finish", "input_shape",
    "input_coating", "input_layer", "input_treatment",
    "output_partnumber",
    "output_material", "output_diameter", "output_hardness", "output_finish", "output_shape",
    "output_coating", "output_layer", "output_treatment",
    "match"
]
ws.append(labels)

# Style label row
label_fill = PatternFill(start_color="FFD966", end_color="FFD966", fill_type="solid")
label_font = Font(bold=True)
for cell in ws[2]:
    cell.fill = label_fill
    cell.font = label_font
    cell.alignment = Alignment(horizontal="center", vertical="center")

# YOUR DATA - Complete format with all input and output specs
# Format: [input_partnumber, input_specs (8 fields), output_partnumber, output_specs (8 fields), match]

your_data = [
    # Row 1: LB-001 → LB-100 (Perfect - all specs match)
    ["LB-001", 
     "Steel", "12mm", "50 HRC", "Polished", "Round", "Zinc", "Layered", "Heat-treated",
     "LB-100",
     "Steel", "12mm", "50 HRC", "Polished", "Round", "Zinc", "Layered", "Heat-treated",
     "perfect"],
    
    # Row 2: LB-002 → LB-101 (Partial - missing hardness in output)
    ["LB-002",
     "Aluminum", "10mm", "45 HRC", "Matte", "Hex", "Galvanized", "Single", "Coated",
     "LB-101",
     "Aluminum", "10mm", "", "Matte", "Hex", "Galvanized", "Single", "Coated",
     "partial"],
    
    # Row 3: LB-003 → LB-102 (Partial - missing coating and treatment in output)
    ["LB-003",
     "Bronze", "15mm", "55 HRC", "Polished", "Square", "Zinc", "Layered", "",
     "LB-102",
     "Bronze", "15mm", "55 HRC", "Polished", "Square", "", "Layered", "",
     "partial"],
    
    # Row 4: NT-210 → NT-215 (No Match - different material, diameter, hardness, shape)
    ["NT-210",
     "Steel", "8mm", "50 HRC", "Polished", "Round", "Zinc", "Layered", "Heat-treated",
     "NT-215",
     "Aluminum", "10mm", "40 HRC", "Matte", "Square", "", "Single", "Coated",
     "no match"],
    
    # Row 5: SC-048 → SC-094 (Perfect - all match)
    ["SC-048",
     "Alloy", "12mm", "50 HRC", "Smooth", "Round", "Zinc", "", "Polished",
     "SC-094",
     "Alloy", "12mm", "50 HRC", "Smooth", "Round", "Zinc", "", "Polished",
     "perfect"],
    
    # Row 6: LB-004 → LB-103 (Perfect - all match)
    ["LB-004",
     "Carbon", "20mm", "60 HRC", "Coated", "Hex", "Galvanized", "Layered", "Heat-treated",
     "LB-103",
     "Carbon", "20mm", "60 HRC", "Coated", "Hex", "Galvanized", "Layered", "Heat-treated",
     "perfect"],
    
    # Row 7: LB-005 → LB-104 (Partial - missing diameter in output)
    ["LB-005",
     "Steel", "25mm", "45 HRC", "Polished", "Round", "Zinc", "Layered", "Coated",
     "LB-104",
     "Steel", "", "45 HRC", "Polished", "Round", "Zinc", "Layered", "Coated",
     "partial"],
]

# Add your data to worksheet
for row in your_data:
    ws.append(row)

# Auto-adjust column widths
for column in ws.columns:
    max_length = 0
    column_letter = column[0].column_letter
    for cell in column:
        try:
            if len(str(cell.value)) > max_length:
                max_length = len(str(cell.value))
        except:
            pass
    adjusted_width = min(max_length + 2, 50)
    ws.column_dimensions[column_letter].width = adjusted_width

# Save file
filename = "your_parts_data.xlsx"
wb.save(filename)

print(f"✅ Excel file created: {filename}")
print(f"\n📊 Contains {len(your_data)} parts:")
print(f"   • Perfect matches: 3 (LB-001, SC-048, LB-004)")
print(f"   • Partial matches: 3 (LB-002, LB-003, LB-005)")
print(f"   • No matches: 1 (NT-210)")
print(f"\n📋 Excel structure:")
print(f"   Row 1: Descriptive headers")
print(f"   Row 2: System labels (input_partnumber, input_material, ..., output_partnumber, output_material, ..., match)")
print(f"   Row 3+: Your 7 parts with complete input and output specifications")
print(f"\n🎯 Each row shows:")
print(f"   • Input part: All 8 specs (material, diameter, hardness, finish, shape, coating, layer, treatment)")
print(f"   • Output part: All 8 specs (same fields)")
print(f"   • Match type: perfect/partial/no match (at the end)")
print(f"\n🚀 To upload:")
print(f"   1. Go to: http://localhost:8000/docs")
print(f"   2. Find: POST /upload_excel")
print(f"   3. Upload: {filename}")
print(f"\n✨ This format matches YOUR original template structure!")
