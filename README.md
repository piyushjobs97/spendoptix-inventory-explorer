# SpendOptix Inventory Explorer

A Streamlit prototype built from the 30-row CSV supplied in the Product Owner take-home exercise.

## Run locally

Requires Python 3.9+.

```bash
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\\Scripts\\activate     # Windows PowerShell
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local URL (usually http://localhost:8501).

## Deploy on Streamlit Community Cloud

1. Create/sign in to GitHub and create a new **public** repository, e.g. `spendoptix-inventory-explorer`.
2. Upload these four files to the repository root: `app.py`, `inventory.csv`, `requirements.txt`, `README.md`.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Select **Create app**, choose the repository, branch `main`, and main file path `app.py`.
5. Click **Deploy** and wait for the build to finish.
6. Open the generated `https://....streamlit.app` URL in a private/incognito window. Confirm the app loads without signing in and test filters, details, CSV export and estimator.
7. Submit that tested URL to SpendOptix. Do not call it live until this final incognito test succeeds.

## Modeling notes

Audience composition, metro share, affinity and floor CPM are explicitly labeled estimates. The supplied file does not contain publisher-level audience cross-tabs or negotiated floors. The app uses transparent heuristics for a product-thinking prototype; validate with publisher media kits before real campaign use.

## AI use disclosure

AI assistance was used to help structure the Streamlit app, implement data transformations and draft the methodology. The input dataset and assignment requirements were provided by the candidate; assumptions and outputs should be reviewed and validated before operational use.
