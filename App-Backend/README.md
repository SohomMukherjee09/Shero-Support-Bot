# Backend quick start

From the repository root, run:

```powershell
python -m pip install -e .
python App-Backend/scripts/load_csv.py
uvicorn shero_backend.api.main:app --app-dir App-Backend/src --reload
```

The loader validates `orders.csv`, `faq.csv`, and `conversations.csv` before replacing
the orders in `App-Backend/data/orders.db`. Run it again after changing CSV data.
The API creates the database table at startup and exposes `GET /health`,
`GET /orders`, and `GET /orders/{order_id}`. An unknown order returns 404.
