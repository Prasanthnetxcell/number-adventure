# Number Adventure

A two-player number game built with Python and Streamlit.

Pick a number from 1 to 100 and dodge the 16 hidden traps
(8 in 1–80, 8 in 81–100). If only one player hits a trap, the other wins.
If both hit traps, it's a draw. Otherwise the bigger number wins.

## Run it locally (Windows)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Or just double-click `run.bat`: it checks Python, creates `.venv`, installs the packages and opens the game.

## Deploy

Push this folder to GitHub, then create an app on
[Streamlit Community Cloud](https://share.streamlit.io) pointing at `app.py`.
