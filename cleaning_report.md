# Cleaning report

Source file: `sample_sales_raw.csv`  
Clean file: `sample_sales_clean.csv`

## Row count

| Step | Rows |
| --- | --- |
| Raw data rows read | 171 |
| Empty rows removed | -12 |
| Duplicate rows removed | -16 |
| **Clean rows written** | **143** |

## Fixes applied

| Fix | Count |
| --- | --- |
| Cells with extra spaces trimmed | 45 |
| Numbers stored as text converted | 23 |
| Dates rewritten as yyyy-mm-dd | 26 |
| City names standardised | 19 |
| Rows flagged: negative quantity | 9 |
| Rows flagged: zero quantity | 6 |

Rows with a negative or zero quantity are kept in the clean file and marked in the `review_flag` column instead of being deleted, so nothing disappears silently.
