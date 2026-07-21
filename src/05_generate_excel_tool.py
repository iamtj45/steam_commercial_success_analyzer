import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
import pandas as pd
import os

def main():
    """
    Phase 4: Excel Launch Simulator Generator (Universal Compatibility Fix)
    """
    csv_path = 'excel_tool/pricing_sensitivity_matrix.xlsx'
    output_path = 'excel_tool/Steam_Launch_Simulator.xlsx'
    
    if not os.path.exists(csv_path):
        print(f"CRITICAL ERROR: Matrix not found at {csv_path}")
        return

    print("Loading pricing sensitivity matrix...")
    df = pd.read_excel(csv_path)
    
    print("Creating Excel workbook...")
    wb = Workbook()
    
    default_sheet = wb.active
    ws_dashboard = wb.create_sheet("Dashboard", 0)
    ws_backend = wb.create_sheet("Backend Data", 1)
    wb.remove(default_sheet)
    
    # ========== STYLING CONSTANTS ==========
    font_header = Font(name='Calibri', size=14, bold=True, color='1F4E79')
    font_label = Font(name='Calibri', size=11, bold=False, color='2F5496')
    font_input = Font(name='Calibri', size=11, bold=False)
    font_footer = Font(name='Calibri', size=9, italic=True, color='7F7F7F')
    
    fill_light_blue = PatternFill(start_color='D9E2F3', end_color='D9E2F3', fill_type='solid')
    fill_light_grey = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')
    fill_soft_green = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
    fill_soft_red = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
    fill_neutral_grey = PatternFill(start_color='E5E5E5', end_color='E5E5E5', fill_type='solid')
    
    thin_border = Border(
        left=Side(style='thin', color='CCCCCC'),
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'),
        bottom=Side(style='thin', color='CCCCCC')
    )
    
    # ========== SHEET 1: DASHBOARD ==========
    print("Building Dashboard sheet...")
    ws_dashboard.title = "Dashboard"
    ws_dashboard.sheet_view.showGridLines = False
    
    ws_dashboard.column_dimensions['A'].width = 35
    ws_dashboard.column_dimensions['B'].width = 30
    
    # Title
    ws_dashboard['A1'] = "Steam Launch Simulator"
    ws_dashboard['A1'].font = Font(name='Segoe UI', size=20, bold=True, color='1F4E79')
    ws_dashboard.merge_cells('A1:C1')
    
    # Input Section
    ws_dashboard['A3'] = "Select Genre:"
    ws_dashboard['A3'].font = font_label
    ws_dashboard['B3'] = ""
    
    ws_dashboard['A4'] = "Select Price Tier:"
    ws_dashboard['A4'].font = font_label
    ws_dashboard['B4'] = ""
    
    ws_dashboard['A5'] = "Development & Marketing Budget ($):"
    ws_dashboard['A5'].font = font_label
    ws_dashboard['B5'] = 0
    
    for cell in ['B3', 'B4', 'B5']:
        ws_dashboard[cell].border = thin_border
        ws_dashboard[cell].font = font_input
    
    # Results Section
    ws_dashboard['A7'] = "RESULTS"
    ws_dashboard['A7'].font = font_header
    ws_dashboard.merge_cells('A7:C7')
    ws_dashboard['A7'].fill = fill_light_blue
    
    ws_dashboard['A8'] = "Median Market Reviews:"
    ws_dashboard['A8'].font = font_label
    ws_dashboard['B8'] = ""
    
    ws_dashboard['A9'] = "Projected Revenue (Net of Steam Fee):"
    ws_dashboard['A9'].font = font_label
    ws_dashboard['B9'] = ""
    
    ws_dashboard['A10'] = "Net Profit / Loss:"
    ws_dashboard['A10'].font = font_label
    ws_dashboard['B10'] = ""
    
    ws_dashboard['A11'] = "Estimated ROI %:"
    ws_dashboard['A11'].font = font_label
    ws_dashboard['B11'] = ""
    
    for cell in ['B8', 'B9', 'B10', 'B11']:
        ws_dashboard[cell].border = thin_border
        ws_dashboard[cell].font = Font(name='Calibri', size=12, bold=True)
        ws_dashboard[cell].fill = fill_light_grey
    
    # Footer
    ws_dashboard['A14'] = "Data Freshness Timestamp: July 2026 | Source: Relational Pipeline Analysis."
    ws_dashboard['A14'].font = font_footer
    ws_dashboard.merge_cells('A14:C14')
    
    # ========== DATA VALIDATION ==========
    genres = sorted(df['genre_name'].unique().tolist())
    genre_str = '"' + ','.join(genres) + '"'
    dv_genre = DataValidation(type="list", formula1=genre_str, allow_blank=False)
    ws_dashboard.add_data_validation(dv_genre)
    dv_genre.add('B3')
    
    price_tiers = sorted(df['price_tier'].unique().tolist())
    price_tier_str = '"' + '","'.join(price_tiers) + '"'
    dv_price = DataValidation(type="list", formula1=price_tier_str, allow_blank=False)
    ws_dashboard.add_data_validation(dv_price)
    dv_price.add('B4')
    
    # ========== SHEET 2: BACKEND DATA ==========
    print("Building Backend Data sheet...")
    
    ws_backend['A1'] = "Helper_Key"
    ws_backend['B1'] = "Genre"
    ws_backend['C1'] = "Price_Tier"
    ws_backend['D1'] = "Median_Reviews"
    
    for cell in ['A1', 'B1', 'C1', 'D1']:
        ws_backend[cell].font = font_header
        ws_backend[cell].fill = fill_light_blue
        ws_backend[cell].border = thin_border
    
    for idx, row in df.iterrows():
        row_num = idx + 2
        genre_val = str(row['genre_name']).strip()
        price_val = str(row['price_tier']).strip()
        helper_value = genre_val + price_val
        
        ws_backend[f'A{row_num}'] = helper_value
        ws_backend[f'B{row_num}'] = genre_val
        ws_backend[f'C{row_num}'] = price_val
        ws_backend[f'D{row_num}'] = row['median_reviews']
        
        for col in ['A', 'B', 'C', 'D']:
            ws_backend[f'{col}{row_num}'].border = thin_border
    
    ws_backend.column_dimensions['A'].width = 40
    ws_backend.column_dimensions['B'].width = 20
    ws_backend.column_dimensions['C'].width = 25
    ws_backend.column_dimensions['D'].width = 20
    
    # Hide Backend Data sheet
    ws_backend.sheet_state = 'hidden'
    
    # ========== DASHBOARD FORMULAS (UNIVERSAL COMPATIBILITY) ==========
    print("Applying Excel formulas...")
    
    # B8: INDEX & MATCH (Works in ALL Excel versions)
    # Formula: =IFERROR(INDEX('Backend Data'!$D$2:$D$1000, MATCH(B3&B4, 'Backend Data'!$A$2:$A$1000, 0)), "No Data")
    ws_dashboard['B8'] = '=IFERROR(INDEX(\'Backend Data\'!$D$2:$D$1000, MATCH(B3&B4, \'Backend Data\'!$A$2:$A$1000, 0)), "No Data")'
    
    # B9: Projected Revenue
    ws_dashboard['B9'] = '=IF(B8="No Data", "N/A - Insufficient Market Data", B8 * 45 * 0.70)'
    
    # B10: Net Profit/Loss
    ws_dashboard['B10'] = '=IF(ISNUMBER(B9), B9 - B5, "N/A")'
    
    # B11: ROI %
    ws_dashboard['B11'] = '=IF(ISNUMBER(B9), B10 / B5, "N/A - Insufficient Market Data")'
    ws_dashboard['B11'].number_format = '0.00%'
    
    # ========== CONDITIONAL FORMATTING ==========
    print("Applying conditional formatting...")
    
    ws_dashboard.conditional_formatting.add(
        'B11',
        CellIsRule(
            operator='greaterThan',
            formula=['0'],
            fill=fill_soft_green,
            font=Font(color='006100', bold=True)
        )
    )
    
    ws_dashboard.conditional_formatting.add(
        'B11',
        CellIsRule(
            operator='lessThan',
            formula=['0'],
            fill=fill_soft_red,
            font=Font(color='9C0006', bold=True)
        )
    )
    
    ws_dashboard.conditional_formatting.add(
        'B11',
        CellIsRule(
            operator='containsText',
            formula=['"N/A"'],
            fill=fill_neutral_grey,
            font=Font(color='7F7F7F')
        )
    )
    
    # ========== SAVE ==========
    print("Saving Excel workbook...")
    wb.save(output_path)
    
    print(f"\n✅ SUCCESS: Excel tool generated at {output_path}")
    print("🔒 Backend Data sheet is now hidden again")
    print(" Switched to INDEX/MATCH for universal Excel compatibility")
    print("\nPhase 4 Complete. Ready for Phase 5 (Tableau Dashboard).")

if __name__ == "__main__":
    main()