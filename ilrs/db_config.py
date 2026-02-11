"""
External Database Configuration
Use this file to configure external database connections
"""

import os

# External MySQL/PostgreSQL Database Settings
# Set these values to connect to your external database

EXTERNAL_DB_CONFIG = {
    # MySQL Configuration for XAMPP
    'mysql': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'ilrs_land_db',                    # Database name
        'USER': 'ilrs_user',                        # Username  
        'PASSWORD': 'ilrs123',                        # Password (use your actual password)
        'HOST': 'localhost',                       # Host (XAMPP uses localhost)
        'PORT': '3306',                           # MySQL port
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    },
    
    # PostgreSQL Example (if you prefer PostgreSQL)
    'postgresql': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'your_database_name',
        'USER': 'your_username',
        'PASSWORD': 'your_password', 
        'HOST': 'your_host',  # e.g., 'your-domain.com' or IP address
        'PORT': '5432',
    },
    
    # Cloud Database Examples
    'aws_rds': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('RDS_DB_NAME', ''),
        'USER': os.environ.get('RDS_USERNAME', ''),
        'PASSWORD': os.environ.get('RDS_PASSWORD', ''),
        'HOST': os.environ.get('RDS_HOSTNAME', ''),
        'PORT': os.environ.get('RDS_PORT', '3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    },
    
    'google_cloud_sql': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('CLOUD_SQL_DB_NAME', ''),
        'USER': os.environ.get('CLOUD_SQL_USERNAME', ''),
        'PASSWORD': os.environ.get('CLOUD_SQL_PASSWORD', ''),
        'HOST': os.environ.get('CLOUD_SQL_HOST', ''),
        'PORT': os.environ.get('CLOUD_SQL_PORT', '3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

def get_external_db_config(provider='mysql'):
    """
    Get database configuration for specified provider
    Providers: 'mysql', 'postgresql', 'aws_rds', 'google_cloud_sql'
    """
    return EXTERNAL_DB_CONFIG.get(provider, EXTERNAL_DB_CONFIG['mysql'])
