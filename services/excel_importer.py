import os
import openpyxl
from models import db
from models.baseline_budget import BaselineBudget, BaselineBudgetComponent

EXCEL_FILE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'CS-Consolidated-Crop-year-wise-2021-22-4 (1).xlsx')

def import_government_data():
    if not os.path.exists(EXCEL_FILE_PATH):
        print(f"Excel file not found at: {EXCEL_FILE_PATH}")
        return False

    if BaselineBudget.query.first() is not None:
        print("Government baseline data already imported in SQLite.")
        return True

    wb = openpyxl.load_workbook(EXCEL_FILE_PATH, data_only=True)
    imported_count = 0
    component_count = 0

    category_mapping = {
        'Seed': 'Seeds',
        'Fertilizer': 'Fertilizer',
        'Manure': 'Fertilizer',
        'Human Labour Total': 'Labour',
        'Machine Labour Total': 'Machinery',
        'Irrigation Charges': 'Irrigation',
        'Insecticides': 'Crop Protection',
        'Miscellaneous': 'Other'
    }

    for sheet_name in wb.sheetnames:
        sheet = wb[sheet_name]
        crop_name = sheet_name.strip()
        if crop_name.lower() == 'paddy':
            crop_name = 'Rice'

        year = "2021-22"

        state_col_map = {}
        for r in range(1, 10):
            row_vals = [sheet.cell(r, c).value for c in range(1, 40)]
            if any(isinstance(x, str) and ('States' in x or 'Andhra' in x or 'Gujarat' in x or 'Punjab' in x) for x in row_vals):
                for c_idx, val in enumerate(row_vals, start=1):
                    if val and isinstance(val, str):
                        val_clean = val.strip()
                        if val_clean not in ['Sl no', 'Items', 'States', 'Items                          States', 'I-']:
                            state_col_map[c_idx] = val_clean
                break

        if not state_col_map:
            continue

        a1_row_idx = None
        for r in range(1, 20):
            item_desc = str(sheet.cell(r, 2).value or "").strip()
            concept = str(sheet.cell(r, 3).value or "").strip()
            sl_no = str(sheet.cell(r, 1).value or "").strip()

            if concept == "A1" and ("Cost of Cultivation" in item_desc or sl_no in ["I-1.1", "1.1"]):
                a1_row_idx = r
                break

        if not a1_row_idx:
            continue

        component_rows = {}
        for r in range(20, sheet.max_row + 1):
            sl_no = str(sheet.cell(r, 1).value or "").strip()
            item_text = str(sheet.cell(r, 2).value or "").strip()
            sub_text = str(sheet.cell(r, 3).value or "").strip()

            if sl_no == '11.4' or item_text == 'Seed':
                component_rows['Seed'] = r
            elif sl_no == '11.5.1' or (item_text == 'Fertilizer & Manure' and sub_text == 'Fertilizer'):
                component_rows['Fertilizer'] = r
            elif sl_no == '11.5.2' or (item_text == 'Fertilizer & Manure' and sub_text == 'Manure'):
                component_rows['Manure'] = r
            elif sl_no == '11.1.4' or (item_text == 'Human Labour' and sub_text == 'Total'):
                component_rows['Human Labour Total'] = r
            elif sl_no == '11.3.3' or (item_text == 'Machine Labour' and sub_text == 'Total'):
                component_rows['Machine Labour Total'] = r
            elif sl_no == '11.6' or item_text == 'Insecticides':
                component_rows['Insecticides'] = r
            elif sl_no == '11.7' or item_text == 'Irrigation Charges':
                component_rows['Irrigation Charges'] = r
            elif sl_no == '11.9' or item_text == 'Miscellaneous':
                component_rows['Miscellaneous'] = r

        for col_idx, state_name in state_col_map.items():
            a1_val = sheet.cell(a1_row_idx, col_idx).value
            if a1_val is not None:
                try:
                    a1_float = float(a1_val)
                    if a1_float > 0:
                        baseline = BaselineBudget(
                            crop=crop_name,
                            state=state_name,
                            year=year,
                            a1_cost_per_hectare=round(a1_float, 2),
                            source=f"DA&FW Government of India (2021-22) - Sheet: {sheet_name}"
                        )
                        db.session.add(baseline)
                        db.session.flush()
                        imported_count += 1

                        for src_label, comp_row_idx in component_rows.items():
                            comp_val = sheet.cell(comp_row_idx, col_idx).value
                            if comp_val is not None:
                                try:
                                    comp_float = float(comp_val)
                                    if comp_float > 0:
                                        target_cat = category_mapping.get(src_label, 'Other')
                                        comp_record = BaselineBudgetComponent(
                                            baseline_budget_id=baseline.id,
                                            category=target_cat,
                                            source_category=src_label,
                                            cost_per_hectare=round(comp_float, 2),
                                            year=year
                                        )
                                        db.session.add(comp_record)
                                        component_count += 1
                                except (ValueError, TypeError):
                                    pass
                except (ValueError, TypeError):
                    pass

    db.session.commit()
    print(f"Import complete! Inserted {imported_count} BaselineBudget records and {component_count} BaselineBudgetComponent records.")
    return True