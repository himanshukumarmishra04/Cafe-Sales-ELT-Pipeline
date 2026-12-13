# Power BI guide (Windows, Power BI Desktop)

`docs/dashboard_preview.png` shows the target layout (a matplotlib sketch, not a Power BI file).

## 1. Load the data
**Local (CSV):** Get Data → Text/CSV → import the 6 files in `data/exports/`:
`fct_sales, dim_product, dim_location, dim_payment_method, dim_date, dq_summary`.
**Snowflake:** Get Data → Snowflake → server `<account>.snowflakecomputing.com`, warehouse `COFFEE_WH`, then select the `COFFEE_SHOP.MARTS` tables.

In Power Query set types: `dim_date[date_day]` and `fct_sales[date_day]` = Date; `revenue`, `price_per_unit` = Fixed decimal; `quantity` = Whole number.

## 2. Model (Model view): star schema, all relationships many-to-one, single direction
| From (fact) | To (dimension) |
|---|---|
| `fct_sales[date_day]` | `dim_date[date_day]` |
| `fct_sales[product_key]` | `dim_product[product_key]` |
| `fct_sales[location_key]` | `dim_location[location_key]` |
| `fct_sales[payment_method_key]` | `dim_payment_method[payment_method_key]` |

Right-click `dim_date` → *Mark as date table* → `date_day`. Sort `month_name` by `month_number` and `day_name` by `day_of_week_number`. `dq_summary` stays unrelated (its own page).

## 3. Measures (create in a `_Measures` table)
```DAX
Total Revenue      = SUM ( fct_sales[revenue] )
Transactions       = DISTINCTCOUNT ( fct_sales[transaction_id] )
Units Sold         = SUM ( fct_sales[quantity] )
Avg Ticket         = DIVIDE ( [Total Revenue], [Transactions] )
Revenue LM         = CALCULATE ( [Total Revenue], DATEADD ( dim_date[date_day], -1, MONTH ) )
Revenue MoM %      = DIVIDE ( [Total Revenue] - [Revenue LM], [Revenue LM] )
Recovered Rows %   = DIVIDE ( CALCULATE ( [Transactions], fct_sales[had_missing_value] = TRUE ), [Transactions] )
```
If `had_missing_value` imports as 0/1, filter with `= 1`.

## 4. Pages
**Page 1: Sales overview**
- KPI cards: Total Revenue, Transactions, Avg Ticket, Revenue MoM %
- Line chart: `dim_date[month_start]` × Total Revenue
- Bar: `dim_product[item_name]` × Total Revenue (legend: `product_category`)
- Donut/bar: `dim_location[location_name]` × Total Revenue
- Slicers: `dim_date[month_name]`, `dim_payment_method[payment_method_name]`

**Page 2: Patterns**
- Column chart by `dim_date[day_name]` (weekday trend), matrix `day_name` × `product_category`
- Bar by payment method

**Page 3: Data quality** (from `dq_summary`)
- Bar chart: `metric` × `row_count`, sorted by `sort_order`; cards for recovered rows and excluded rows
- Add a text box: "Rows are excluded, not guessed. See dbt tests."

## 5. Notes
- "Location" in this data is the **sales channel** (in-store vs takeaway), not a geographic region. Do not label it "region".
- Share a screenshot/PDF of the report as a fallback if the live file will not open in a call.
