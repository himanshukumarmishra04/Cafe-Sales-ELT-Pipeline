-- Step 1: get the CSV into the stage. Pick ONE:
--   (a) Snowsight UI: Data > Databases > COFFEE_SHOP > RAW > Stages > CAFE_STAGE > "+ Files"
--   (b) SnowSQL / Snowflake CLI:
--         PUT file:///ABSOLUTE/PATH/coffee-shop-elt/data/raw/dirty_cafe_sales.csv @COFFEE_SHOP.RAW.CAFE_STAGE AUTO_COMPRESS=TRUE;

-- Step 2: copy from the stage into the raw table (column order matches the CSV).
COPY INTO COFFEE_SHOP.RAW.CAFE_SALES
  (transaction_id, item, quantity, price_per_unit, total_spent, payment_method, location, transaction_date)
FROM @COFFEE_SHOP.RAW.CAFE_STAGE
FILE_FORMAT = (FORMAT_NAME = COFFEE_SHOP.RAW.CAFE_CSV)
ON_ERROR = 'ABORT_STATEMENT';

-- Step 3: sanity check (expect 10,150 rows for the generated file)
SELECT COUNT(*) FROM COFFEE_SHOP.RAW.CAFE_SALES;
