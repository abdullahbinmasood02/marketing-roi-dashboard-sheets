# Google Sheets version

The `.xlsx` imports directly: Google Sheets > File > Import > Upload >
`Marketing_ROI_Dashboard.xlsx`. All SUMIFS/IF formulas keep working.

In native Google Sheets the same dashboard gets simpler with QUERY and
ARRAYFORMULA. These are the idiomatic versions used in the Sheets build:

## Channel league table (one formula replaces the whole SUMIFS block)

```
=QUERY(RawData!A2:O,
 "SELECT B, SUM(D), SUM(I), SUM(D)/SUM(H), SUM(I)/SUM(D)
  WHERE A IS NOT NULL " &
  IF(DashSelMonth<>"All"," AND MONTH(A)+1 = "&DashSelMonth,"") & "
  GROUP BY B
  ORDER BY SUM(I)/SUM(D) DESC
  LABEL B 'Channel', SUM(D) 'Spend', SUM(I) 'Revenue',
        SUM(D)/SUM(H) 'CAC', SUM(I)/SUM(D) 'ROAS'", 0)
```

## Self-extending metric columns (no formula dragging, ever)

```
// CAC for every data row automatically
=ARRAYFORMULA(IF(LEN(A2:A)=0,"",
   IF(H2:H=0,"no conv.", ROUND(D2:D/H2:H,2))))

// ROAS with divide-by-zero guard
=ARRAYFORMULA(IF(LEN(A2:A)=0,"", IFERROR(ROUND(I2:I/D2:D,2),0)))
```

## Per-channel weekly spend sparkline (KPI cards)

```
=SPARKLINE(
  QUERY(RawData!A2:O,
   "SELECT SUM(D) WHERE B='"&$A4&"' GROUP BY WEEK(A) ORDER BY WEEK(A)",0),
  {"charttype","column";"color","#16a34a"})
```

## CAC drift alert (conditional formatting, custom formula)

Applied to the weekly CAC column; fires when a channel-week runs 20% over
its trailing 8-week average:

```
=$N2 > 1.2 * AVERAGEIFS($N:$N, $B:$B, $B2, $A:$A, ">="&($A2-56), $A:$A, "<"&$A2)
```
