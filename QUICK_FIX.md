# 🔧 QUICK FIX GUIDE - ILRS Setup Issues

## ❌ ERROR RESOLUTION

### Error 1: Missing log directory
**Problem**: `FileNotFoundError: [Errno 2] No such file or directory: 'logs/audit.log'`

**Solution**: The logs directory has been created. Now run:

```bash
# Activate your virtual environment first
ilrs_env\Scripts\activate

# Then run migrations
python manage.py makemigrations
python manage.py migrate
```

### Error 2: Missing pkg_resources
**Problem**: `ModuleNotFoundError: No module named 'pkg_resources'`

**Solution**: Install setuptools first:

```bash
# Activate virtual environment
ilrs_env\Scripts\activate

# Install setuptools
pip install setuptools

# Install all requirements
pip install -r requirements.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate
```

## 🚀 COMPLETE SETUP COMMANDS

### Step 1: Create Virtual Environment
```bash
python -m venv ilrs_env
ilrs_env\Scripts\activate
```

### Step 2: Install Dependencies
```bash
pip install setuptools
pip install -r requirements.txt
```

### Step 3: Setup Environment
```bash
copy .env.example .env
# Edit .env with your database credentials
```

### Step 4: Database Setup
```sql
-- Create MySQL database
CREATE DATABASE ilrs_land_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'ilrs_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON ilrs_land_db.* TO 'ilrs_user'@'localhost';
FLUSH PRIVILEGES;
```

### Step 5: Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Create Superuser
```bash
python manage.py createsuperuser
```

### Step 7: Start Server
```bash
python manage.py runserver
```

## 🔍 TROUBLESHOOTING

### Python Command Issues
If `python` doesn't work, try:
- `python3`
- `py`
- Full path: `C:\Users\S\AppData\Local\Programs\Python\Python311\python.exe`

### Permission Issues
Run Command Prompt as Administrator if you encounter permission errors.

### Database Connection Issues
1. Ensure MySQL is running
2. Check credentials in .env file
3. Verify database exists

### Port Already in Use
```bash
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

## 🎯 ALTERNATIVE: DOCKER SETUP

If local setup fails, use Docker:

```bash
# Build and run
docker-compose up -d

# Initialize database
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser

# Access application
# http://localhost:8000
```

## 📞 GETTING HELP

If you still face issues:

1. **Check Python Version**: Must be 3.9+
2. **Check MySQL Version**: Must be 8.0+
3. **Check Virtual Environment**: Must be activated
4. **Check .env File**: Must exist with correct credentials

### Common Solutions
- Restart your terminal/command prompt
- Clear pip cache: `pip cache purge`
- Reinstall virtual environment
- Use Docker instead of local setup

## ✅ SUCCESS INDICATORS

When setup is successful, you should see:
- `Operations to perform:` during migrations
- `Superuser created successfully` 
- `Starting development server at http://127.0.0.1:8000/`

Then access:
- **Main App**: http://localhost:8000
- **Admin**: http://localhost:8000/admin
- **Health**: http://localhost:8000/health/

The system is ready once you can access these URLs! 🎉
