-- Run once in a Snowsight worksheet (free trial account is fine).
-- NOTE: written to standard Snowflake syntax, but not executed in the environment where this project was built.
USE ROLE ACCOUNTADMIN;

CREATE WAREHOUSE IF NOT EXISTS COFFEE_WH
  WAREHOUSE_SIZE = 'XSMALL' AUTO_SUSPEND = 60 AUTO_RESUME = TRUE INITIALLY_SUSPENDED = TRUE;

CREATE DATABASE IF NOT EXISTS COFFEE_SHOP;
CREATE SCHEMA IF NOT EXISTS COFFEE_SHOP.RAW;
CREATE SCHEMA IF NOT EXISTS COFFEE_SHOP.STAGING;
CREATE SCHEMA IF NOT EXISTS COFFEE_SHOP.MARTS;

USE WAREHOUSE COFFEE_WH;
USE SCHEMA COFFEE_SHOP.RAW;

CREATE OR REPLACE FILE FORMAT CAFE_CSV
  TYPE = CSV SKIP_HEADER = 1 FIELD_OPTIONALLY_ENCLOSED_BY = '"' EMPTY_FIELD_AS_NULL = TRUE;

CREATE OR REPLACE STAGE CAFE_STAGE FILE_FORMAT = CAFE_CSV;

-- Raw table: everything is text, loaded as-is. Cleaning happens in dbt.
CREATE OR REPLACE TABLE CAFE_SALES (
  transaction_id   VARCHAR,
  item             VARCHAR,
  quantity         VARCHAR,
  price_per_unit   VARCHAR,
  total_spent      VARCHAR,
  payment_method   VARCHAR,
  location         VARCHAR,
  transaction_date VARCHAR,
  _loaded_at       TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);
