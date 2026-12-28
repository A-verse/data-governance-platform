@echo off
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dbt.txt
python scripts\download_movielens_20m.py
 echo.
echo Setup complete. Activate with: .venv\Scripts\activate
 echo Then run: cd dbt_project ^&^& dbt seed ^&^& dbt build
pause
