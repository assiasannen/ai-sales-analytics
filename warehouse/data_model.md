# Data Model

The target model is a star schema, but this first version does not assume the Kaggle dataset columns.

Conceptual shape:

```text
                dim_customer
                     |
                     |
dim_product --- fact_sales --- dim_date
                     |
                     |
                dim_location
                     |
                     |
                dim_channel
```

Potential dimensions: `dim_date`, `dim_customer`, `dim_product`, `dim_location`, and `dim_channel`.

Potential fact table: `fact_sales`.

These names are placeholders for portfolio planning. They must be confirmed after dataset inspection and column mapping.
