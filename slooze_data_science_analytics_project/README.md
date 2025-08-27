# Slooze Take-Home: Inventory, Purchase & Sales Analytics (Wine & Spirits)

This repo is a **complete, runnable solution** that covers:
- **Demand Forecasting**
- **ABC Analysis**
- **EOQ (Economic Order Quantity)**
- **Reorder Point (ROP) + Safety Stock**
- **Lead Time Analysis**
- **Extra Insights:** Inventory turnover, stock aging, supplier performance, revenue-at-risk

> All work is inside a single notebook for convenience: `notebooks/WineSpirits_Analytics.ipynb`,
> plus helper functions in `scripts/inventory_utils.py`.

## ✅ How to Run (Local)

1. **Clone or unzip** this project.
2. Put your dataset file(s) into the `data/` folder. CSV or Excel supported.
3. Create a Python environment and install requirements:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Launch Jupyter and open the notebook:
   ```bash
   jupyter notebook notebooks/WineSpirits_Analytics.ipynb
   ```
5. In the first cell, **set the correct file name(s)** for your data. Then run cells top-to-bottom.

---

## 📦 Expected Schema (You can map your columns)
The notebook allows you to **map your own column names** to the expected ones via a dictionary.
Below are the logical fields we use:

**Sales / Inventory**
- `txn_date` (datetime)
- `sku_id` (string/int)
- `sku_name` (string)
- `category` (string)
- `location` (string)
- `qty_sold` (numeric)
- `unit_price` (numeric)
- `on_hand` (numeric) — stock on hand (optional)
- `purchase_qty` (numeric) — optional if integrated with purchases
- `supplier_id` (string/int, optional)

**Purchases / Supply**
- `po_id` (string/int)
- `order_date` (datetime)
- `receipt_date` (datetime)
- `supplier_id` (string/int)
- `sku_id` (string/int)
- `ordered_qty` (numeric)
- `received_qty` (numeric)

> If your dataset differs, just update the column mapping dict in the notebook.

---

## 🧠 Methods & Formulas

### Demand Forecasting
- **Exponential Smoothing (ETS)** via `statsmodels`
- Trained per top-N SKUs (by revenue) with category-level fallback
- Accuracy: RMSE/MAE via rolling-origin split

### ABC Analysis
- Based on **cumulative revenue contribution**:
  - A: ~80% of revenue
  - B: next ~15%
  - C: last ~5%
- Thresholds can be tuned

### EOQ
\[ EOQ = \sqrt{\frac{2DS}{H}} \]
- `D` = Annual demand (per SKU)
- `S` = Ordering cost per order (configurable)
- `H` = Holding cost per unit per year (configurable, e.g., % of unit cost)

### Reorder Point (ROP) + Safety Stock
- Daily demand mean `μ_d`, std `σ_d`, lead time `L`
- Service level `z` (e.g., 1.65 for ~95%)
\[ ROP = μ_d \cdot L + z \cdot σ_d \cdot \sqrt{L} \]

### Lead Time Analysis
- From `order_date` → `receipt_date`
- Supplier-level mean/median lead time & variability
- Flags **slow/unreliable** suppliers

### Extra
- **Inventory Turnover** = COGS / Avg Inventory
- **Stock Aging** via last movement date
- **Revenue-at-Risk** due to stockouts

---

## 📤 Deliverables
- Notebook outputs (CSVs) written into `data/outputs/`
- Clean code in `scripts/inventory_utils.py`
- Clear business recommendations at the end of notebook

---

## 📝 Notes
- The notebook includes a **synthetic data fallback** so you can run it end-to-end even without real data first.
- Replace the synthetic generation with your actual datasets in the first cell.

Good luck and have fun!
