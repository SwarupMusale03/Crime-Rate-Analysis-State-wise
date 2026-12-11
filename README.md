# India Crime Rate Analysis — Streamlit Dashboard

## Files
- `app.py`: Streamlit dashboard
- `crime_clean.csv`: 36 individual States/UTs with the notebook's calculated columns
- `crime_totals.csv`: 3 aggregate rows kept separately
- `requirements.txt`: Python dependencies

## Run locally
1. Install Python 3.9+.
2. Open a terminal in this folder.
3. Create and activate a virtual environment (recommended).
4. Install dependencies:
   `pip install -r requirements.txt`
5. Run:
   `streamlit run app.py`

## Notes
- The dashboard uses the column names in the supplied notebook.
- Weighted recorded crime rate is calculated as total recorded crimes divided by total population in lakhs.
- Mean chargesheeting rate is an unweighted mean across the selected jurisdictions.
- Recorded crime statistics do not directly measure all actual criminal activity.
