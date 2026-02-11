@echo off
echo ========================================
echo ILRS - Intelligent Land Registry System
echo ========================================
echo.

echo Step 1: Installing setuptools...
py -m pip install setuptools
echo.

echo Step 2: Installing all requirements...
py -m pip install -r requirements.txt
echo.

echo Step 3: Creating log file...
if not exist "logs" mkdir logs
echo. > logs\audit.log
echo.

echo Step 4: Running migrations...
py manage.py makemigrations
echo.

echo Step 5: Applying migrations...
py manage.py migrate
echo.

echo Step 6: Creating superuser...
py manage.py createsuperuser
echo.

echo Step 7: Starting server...
py manage.py runserver
echo.

pause
