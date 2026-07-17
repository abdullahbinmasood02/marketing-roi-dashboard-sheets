"""Build Marketing_ROI_Dashboard.xlsx with live formulas from the CSV.

RawData: 2,496 campaign-week rows with formula-computed CTR/CPC/CPL/CAC/ROAS
Dashboard: SUMIFS channel league table + KPI cards + CAC heatmap formatting
Opens in Excel or imports straight into Google Sheets (File > Import).
"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
GREEN, DARK, LIGHT = "16A34A", "14532D", "DCFCE7"

def main() -> None:
    df = pd.read_csv(ROOT / "data" / "campaign_weeks.csv")
    wb = Workbook()

    # ---------- RawData ----------
    ws = wb.active
    ws.title = "RawData"
    headers = list(df.columns) + ["CTR", "CPC", "CPL", "CAC", "ROAS"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", start_color=DARK)
    for i, row in enumerate(df.itertuples(index=False), start=2):
        ws.append(list(row))
        e, f, g, h, ii = f"E{i}", f"F{i}", f"G{i}", f"H{i}", f"I{i}"
        d = f"D{i}"
        ws[f"K{i}"] = f"=IF({e}=0,0,{f}/{e})"                # CTR
        ws[f"L{i}"] = f"=IF({f}=0,0,{d}/{f})"                # CPC
        ws[f"M{i}"] = f'=IF({g}=0,"no leads",{d}/{g})'       # CPL
        ws[f"N{i}"] = f'=IF({h}=0,"no conv.",{d}/{h})'       # CAC
        ws[f"O{i}"] = f"=IF({d}=0,0,{ii}/{d})"               # ROAS (click-attr)
    ws.freeze_panes = "A2"

    # ---------- Dashboard ----------
    dash = wb.create_sheet("Dashboard")
    dash["A1"] = "Marketing ROI Dashboard"
    dash["A1"].font = Font(bold=True, size=16, color=DARK)
    dash["A2"] = "All figures are live formulas over RawData. Change the data, everything recalculates."
    dash["A2"].font = Font(italic=True, size=9)

    kpis = [("Total spend", "=SUM(RawData!D:D)", "$#,##0"),
            ("Click-attr revenue", "=SUM(RawData!I:I)", "$#,##0"),
            ("Blended ROAS", "=SUM(RawData!I:I)/SUM(RawData!D:D)", "0.00x"),
            ("Blended CAC", "=SUM(RawData!D:D)/SUM(RawData!H:H)", "$#,##0.00")]
    for col, (label, formula, fmt) in enumerate(kpis):
        c = get_column_letter(col * 2 + 1)
        dash[f"{c}4"] = label
        dash[f"{c}4"].font = Font(bold=True, size=9, color="6B786B")
        dash[f"{c}5"] = formula
        dash[f"{c}5"].font = Font(bold=True, size=14, color=DARK)
        dash[f"{c}5"].number_format = fmt

    dash["A8"] = "Channel league table"
    dash["A8"].font = Font(bold=True, size=12)
    cols = ["Channel", "Spend", "Revenue (click)", "Revenue (platform)",
            "Customers", "CAC", "ROAS (click)", "ROAS (platform)"]
    dash.append([])  # row 9 spacer replaced below
    for j, h in enumerate(cols, start=1):
        cell = dash.cell(row=9, column=j, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", start_color=GREEN)
    channels = sorted(df["channel"].unique())
    for r, ch in enumerate(channels, start=10):
        dash.cell(row=r, column=1, value=ch)
        rng = "RawData!B:B"
        dash.cell(row=r, column=2, value=f'=SUMIFS(RawData!D:D,{rng},A{r})').number_format = "$#,##0"
        dash.cell(row=r, column=3, value=f'=SUMIFS(RawData!I:I,{rng},A{r})').number_format = "$#,##0"
        dash.cell(row=r, column=4, value=f'=SUMIFS(RawData!J:J,{rng},A{r})').number_format = "$#,##0"
        dash.cell(row=r, column=5, value=f'=SUMIFS(RawData!H:H,{rng},A{r})').number_format = "#,##0"
        dash.cell(row=r, column=6, value=f'=IF(E{r}=0,"-",B{r}/E{r})').number_format = "$#,##0.00"
        dash.cell(row=r, column=7, value=f'=IF(B{r}=0,0,C{r}/B{r})').number_format = "0.00x"
        dash.cell(row=r, column=8, value=f'=IF(B{r}=0,0,D{r}/B{r})').number_format = "0.00x"
    last = 9 + len(channels)
    dash.conditional_formatting.add(
        f"G10:G{last}",
        ColorScaleRule(start_type="min", start_color="C2604E",
                       end_type="max", end_color=GREEN))
    dash["A17"] = "Display gap = attribution inflation: platform-reported counts view-throughs."
    dash["A17"].font = Font(italic=True, size=9, color="6B786B")
    for col, w in zip("ABCDEFGH", [20, 12, 14, 15, 11, 10, 12, 14]):
        dash.column_dimensions[col].width = w
    for c in "DEFGHIJKLMNO":
        ws.column_dimensions[c].width = 11

    wb.save(ROOT / "Marketing_ROI_Dashboard.xlsx")
    print("workbook written:", (ROOT / "Marketing_ROI_Dashboard.xlsx").stat().st_size // 1024, "KB")

if __name__ == "__main__":
    main()
