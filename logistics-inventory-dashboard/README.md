# Logistics & Inventory Performance Dashboard (Power BI)

A three-page Power BI report for a luxury footwear brand's North American 3PL network: four distribution centers (New Jersey, California, Toronto, Mexico City), six carriers, and stock shipped in from factories in Italy and Spain. It shows where deliveries run late, which carriers carry the risk, and where system stock and physical counts disagree.

![Executive Overview](screenshots/01_executive_overview.png)

> **Data note:** all data is synthetic, generated with `scripts/generate_data.py` (fixed random seed, so it reproduces exactly). The brand, partners and SKUs are fictional. No company data was used.

## Key findings

| Finding | Number | Next step |
| --- | --- | --- |
| Peak season hurts delivery | On-time falls from ~93% to 76% (Nov 2025) and 80% (Nov 2026) | Book peak carrier capacity and 3PL labor by October; add a day to Nov–Dec promise dates |
| Mexico is late at both ends | 80.3% on-time outbound; 18.8% of inbound POs on time (other DCs 40–49%) | Split the delay into inbound, customs and last mile before changing carriers |
| Carrier return rates are a channel effect | FedEx 7.6% and DHL 6.9% vs. under 1.5% for others, because they carry only e-commerce | Compare carriers within a channel |
| Stock accuracy needs attention | 84.5% of cycle counts match; net shrink of 249 units; 17.3% of stock value aged 180+ days | Root-cause counts in Leather Goods and Beauty; plan aged stock for outlet or transfer |

## Report pages

| Page | What it shows |
| --- | --- |
| Executive Overview | Six KPIs, monthly on-time trend, on-time by DC |
| Delivery & Carriers | On-time, transit days and returns by carrier and channel |
| Inventory & Inbound | Count accuracy by category, inventory aging, inbound on-time by factory |

One DC filter is synced across all three pages.

## Data model

Star schema, 10 tables, 15 one-to-many relationships, single filter direction.

| Dimensions | Facts |
| --- | --- |
| `dim_product` (105 SKUs, 7 categories) | `fact_outbound_shipments` (26,059 rows) |
| `dim_location` (4 DCs, 13 boutiques) | `fact_inbound_receipts` (741 POs) |
| `dim_carrier` (6) | `fact_inventory_snapshot` (monthly, 9,660 rows) |
| `dim_date` (Jan 2025 – Nov 2026) | `fact_returns`, `fact_3pl_productivity`, `fact_forecast` |

## Data cleaning (Power Query)

The generator plants three data-quality problems that real partner data tends to have:

1. **35 duplicate shipment rows** – removed.
2. **12 spellings of 6 carrier codes** (`ups`, `FedEx`, `CPC ` with a trailing space…) – trimmed, uppercased and mapped.
3. **45 "Delivered" orders with no delivery date** – flagged in a `data_quality_flag` column, not deleted, so the gap stays visible.

Calculated columns: `days_to_ship`, `delivery_days`, `on_time_flag`.

## DAX measures worth a look

Inventory is a point-in-time number, so it reads the latest snapshot instead of summing months:

```dax
Inventory Value =
VAR d = MAX ( fact_inventory_snapshot[snapshot_date] )
RETURN
    CALCULATE ( SUM ( fact_inventory_snapshot[inventory_value_usd] ), fact_inventory_snapshot[snapshot_date] = d )
```

Returns have no carrier, so return rate traces each return back to its shipment:

```dax
Return Rate % =
DIVIDE (
    CALCULATE ( SUM ( fact_returns[units_returned] ),
        TREATAS ( VALUES ( fact_outbound_shipments[shipment_id] ), fact_returns[shipment_id] ) ),
    [Units Shipped]
)
```

POs still in transit are excluded from inbound on-time, instead of counting a blank date as "on time":

```dax
Inbound On-Time % =
VAR received = FILTER ( fact_inbound_receipts, NOT ISBLANK ( fact_inbound_receipts[actual_receipt_date] ) )
RETURN
    DIVIDE (
        COUNTROWS ( FILTER ( received, fact_inbound_receipts[actual_receipt_date] <= fact_inbound_receipts[planned_arrival_date] ) ),
        COUNTROWS ( received )
    )
```

## Validation

Every KPI was recomputed in Python and compared with the report. This caught two missing relationships (inventory KPIs ignored the DC filter), a carrier return rate inflated to 66%, and in-transit POs counted as on time. All were fixed.

## Repository contents

```
data/          10 CSV tables (synthetic)
scripts/       generate_data.py (dataset), make_backgrounds.py (page backgrounds)
theme/         Power BI theme JSON and page background images
screenshots/   report page images
docs/          case study PDF
```

## How to open

1. Install [Power BI Desktop](https://powerbi.microsoft.com/desktop/) (free, Windows).
2. Open `Logistics_Inventory_Dashboard.pbix`. If Power BI asks for the data, point it to the `data/` folder (Transform data → Data source settings → Change source).
3. To rebuild the data: `python scripts/generate_data.py` (needs `numpy` and `pandas`).

## Tools

Power BI Desktop · Power Query · DAX · Python (pandas, NumPy) · Pillow

---

**Yinyi Zhu** · M.S. Marketing Analytics (STEM), Simon Business School, University of Rochester · [LinkedIn](https://linkedin.com/in/yinyizhu-analytics)
