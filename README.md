# India Employer Intelligence Dashboard

Interactive company reviews and workplace intelligence dashboard built with Streamlit, Pandas and Plotly.

## Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Upload the cleaned CSV or Excel dataset using the app sidebar. The raw dataset is intentionally not included in this repository.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Sign in at https://share.streamlit.io/ using the same GitHub account.
3. Select Create app, choose this repository and branch, and set the main file path to app.py.
4. Deploy, then upload your dataset through the app.

## Data privacy

Do not commit private, licensed, or personally identifiable source data. This app uses an in-app file uploader and does not require the dataset to be stored in GitHub.
