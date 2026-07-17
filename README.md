# Marketing Campaign ROI Dashboard (Google Sheets / Excel)

A self-maintaining marketing performance workbook: paste weekly campaign
exports into one tab and every metric, league table, and alert recalculates.
Built to answer "where should the next dollar go?" without an analyst
rebuilding a slide deck every month.

## What's here

| File | What it is |
|---|---|
| `Marketing_ROI_Dashboard.xlsx` | The workbook: RawData (2,496 rows, live CTR/CPC/CPL/CAC/ROAS formulas) + Dashboard (SUMIFS league table, KPI cards, CAC heatmap) |
| `GOOGLE_SHEETS_FORMULAS.md` | The idiomatic Sheets layer: QUERY league table, ARRAYFORMULA metrics, SPARKLINE cards, CAC-drift alert rule |
| `data/campaign_weeks.csv` | 12 months x 6 channels x 8 campaigns of realistic data |
| `src/generate_data.py` | Seeded generator (the data is simulated and says so) |
| `src/build_workbook.py` | Builds the xlsx from the CSV with openpyxl |

## The story the dashboard surfaces

- **Email: 8.3x ROAS on 6% of spend.** The most under-funded channel.
- **Paid social CAC more than doubled** across H2 ($34 to $76) while search
  held flat: exactly the drift that monthly slide reporting hides and the
  weekly alert rule catches in week 2.
- **Display: 3.5x platform-reported vs 1.0x click-attributed.** The workbook
  carries both columns so budget decisions use the conservative number.
- **Branded search posts 9.3x** but is flagged for incrementality (brand
  traffic converts anyway); the README of record recommends a geo holdout.

## Reproduce

```bash
pip install pandas openpyxl
python src/generate_data.py     # regenerates the CSV (seeded)
python src/build_workbook.py    # rebuilds the xlsx with formulas
```

Import to Google Sheets: File > Import > Upload > the xlsx. Formulas survive.
