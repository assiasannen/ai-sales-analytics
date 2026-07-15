# DAX Measures

Generic templates to adapt after the dataset and warehouse model are confirmed.

```DAX
Total Revenue =
SUM(fact_sales[revenue])
```

```DAX
Revenue Previous Period =
CALCULATE([Total Revenue], DATEADD(dim_date[date], -1, MONTH))
```

```DAX
Revenue Growth % =
DIVIDE([Total Revenue] - [Revenue Previous Period], [Revenue Previous Period])
```
