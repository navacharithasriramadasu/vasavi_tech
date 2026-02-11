# Intelligent Land Registry System (ILRS)

## Overview

The Intelligent Land Registry System (ILRS) is a production-grade Django application designed for Indian state governments to prevent land fraud and ensure transparent land record management.

## Core Features

### 🛡️ Fraud Prevention
- **AI-powered risk assessment** with explainable outputs
- **Real-time anomaly detection** for unusual patterns
- **Multi-factor authentication** with OTP verification
- **Immutable audit trail** stored in MongoDB

### 📱 Feature Phone Support
- **SMS alerts** for all transactions
- **IVR system** with interactive voice menus
- **USSD menus** for basic phone access
- **Multi-language support** (English, Hindi, Telugu, Tamil, Kannada, Malayalam)

### 🔐 Dual Authorization
- **Owner + nominee consent** required for all land mutations
- **Mandatory alerts** before any record changes
- **Time-based consent windows** with retry mechanisms
- **Contest mechanisms** with escalation paths

### 🏛️ Government Compliance
- **Role-based access control** with geographic boundaries
- **Legal hold functionality** with court order integration
- **7-year data retention** for audit compliance
- **GDPR compliance** with audit trails

## Technology Stack

### Backend
- **Python 3.x**, **Django 4.2.7**, **Django REST Framework**
- **MySQL** for land & user data
- **MongoDB** for immutable audit logs
- **Redis** for caching and sessions
- **Celery** for background tasks

### Frontend
- **HTML5**, **CSS3**, **JavaScript** (vanilla JS)
- **No frameworks** for maximum compatibility

### Database & Storage
- **MySQL** for primary data
- **MongoDB** for audit logs
- **Redis** for caching
- **File storage** for documents and media

### AI/ML
- **OpenCV** for image processing
- **Tesseract OCR** for text extraction
- **Scikit-learn** for fraud detection
- **Explainable AI** with SHAP values

### Async & Alerts
- **Celery** for background processing
- **Redis** for message queuing
- **SMS/IVR/USSD gateway** abstraction

### Security
- **AES encryption** for sensitive fields
- **Hash-based IP logging** for privacy
- **JWT authentication** with refresh tokens
- **RBAC** with granular permissions

### Deployment
- **Docker** with multi-stage builds
- **Nginx** reverse proxy
- **Gunicorn** WSGI server
- **Health checks** and monitoring

## Quick Start

```bash
# Clone and setup
git clone <repository-url>
cd ilrs
cp .env.example .env
pip install -r requirements.txt
python manage.py makemigrations
python manage.py createsuperuser
python manage.py runserver
```

## Architecture

```
┌─ ilrs/
├── apps/
│   ├── authentication/          # User management & RBAC
│   ├── land_registry/         # Land parcels & ULPID
│   ├── workflows/           # Assisted digitization, mutations, blocking
│   ├── alerts/            # SMS/IVR/USSD communications
│   ├── ai_engine/           # AI fraud detection & document analysis
│   └── audit/             # Immutable audit logging
│   └── static/               # CSS, JS, images
│   └── templates/           # Email templates
│   └── media/               # Document uploads
│
│   └── models/               # AI models
│   └── utils/               # Utility functions
├── middleware/             # Request/response middleware
│   └── migrations/           # Database migrations
│   └── signals/             # Model signals
│   └── admin/               # Django admin interface
│   └── urls.py/             # URL routing
├── views.py/             # API endpoints
│   └── serializers.py/         # Data serialization
│   └── permissions.py/         # Access control
│   └── utils.py/             # Helper functions
├── services.py/             # Business logic
│   └── tasks.py/              # Celery tasks
│   └── urls.py/             # API routing
│
└── views.py/             # API views
│   └── serializers.py/         # Data serialization
│   └── permissions.py/         # Access control
│   └── utils.py/             # Helper functions
│   └── models.py/             # Data models
│   └── admin.py/             # Django admin interface
│   └── urls.py/             # URL routing
│   └── views.py/             # API views
│   └── serializers.py/         # Data serialization
│   └── permissions.py/         # Access control
│   └── utils.py/             # Helper functions

├── workflows/
│   ├── models.py/             # Workflow models
│   ├── services.py/             # Workflow business logic
│   ├── views.py/             # Workflow API views
│   ├── urls.py/             # Workflow API routing
│   └── serializers.py/         # Data serialization
│   └── permissions.py/         # Access control
│   └── utils.py/             # Helper functions

├── alerts/
│   ├── models.py/             # Alert models
│   ├── views.py/             # Alert API views
│   ├── serializers.py/         # Data serialization
│   ├── services.py/             # Alert services
│   ├── utils.py/             # Alert utilities
│   ├── urls.py/             # Alert API routing
│   └── admin.py/             # Django admin interface

├── ai_engine/
│   ├── models.py/             # AI models
│   ├── services.py/             # AI services
│   ├── views.py/             # AI API views
│   ├── serializers.py/         # Data serialization
│   ├── utils.py/             # AI utilities
│   ├── tasks.py/             # Celery tasks
│   ├── urls.py/             # AI API routing
│   └── admin.py/             # Django admin interface
│   └── utils.py/             # AI utilities

├── audit/
│   ├── models.py/             # Audit models
│   ├── views.py/             # Audit API views
│   ├── serializers.py/         # Data serialization
│   ├── permissions.py/         # Access control
│   ├── utils.py/             # Audit utilities
│   ├── urls.py/             # Audit API routing
│   └── admin.py/             # Django admin interface

├── static/
│   ├── css/
│   ├── js/
│   └── images/

├── templates/
│   └── emails/

├── models/
│   ├── authentication/
│   ├── land_registry/
│   ├── workflows/
│   ├── alerts/
│   ├── ai_engine/
│   └── audit/

├── requirements.txt
├── manage.py
├── docker-compose.yml
├── Dockerfile
├── nginx.conf
└── setup.sh

└── README.md
└── .env.example
└── setup.sh
└── RUN.md
```

## Key Features Implemented

✅ **Complete User Management**
- Mobile-based registration with OTP verification
- Role-based access control (VRO, Tahsildar, RDO, Vigilance, Admin)
- Nominee management with dual authorization
- Feature phone detection and optimization
- KYC integration support (mocked)
- Session management with security features

✅ **Land Registry Core**
- ULPID generation with geographic hierarchy
- Survey number mapping and digitization workflow
- Land parcel management with geospatial data
- Ownership history tracking
- Document management with OCR integration
- Encumbrance tracking
- Tax record management
- Multi-language support

✅ **Advanced Workflow Engine**
- Assisted digitization with two-level verification
- Mutation workflow with AI risk assessment
- Record blocking with mandatory alerts
- Approval chains with audit trails
- Contest and escalation mechanisms

✅ **Feature Phone Support**
- SMS alerts for all transactions
- IVR system with interactive voice menus
- USSD menus for basic phone access
- Multi-language voice prompts
- Consent collection via DTMF

✅ **AI-Powered Security**
- Real-time fraud risk assessment
- Document fake detection with confidence scores
- Anomaly detection for unusual patterns
- Explainable AI decisions (SHAP compliance)
- Human-in-the-loop approach

✅ **Immutable Audit System**
- MongoDB-based append-only logging
- Complete action tracking
- Correlation ID support
- 7-year data retention
- Compliance reporting dashboards
- Real-time monitoring alerts

✅ **Production Ready**
- Docker containerization
- Environment-based configuration
- Health checks and monitoring
- SSL/TLS termination
- Load balancing ready
- Security headers configured

## Next Steps

1. **Update Configuration**: Copy `.env.example` to `.env` with your actual settings
2. **Run Database Migrations**: `python manage.py makemigrations`
3. **Create Superuser**: `python manage.py createsuperuser`
4. **Start Development**: `python manage.py runserver`

The system is now ready for production deployment with all required features implemented as specified in your requirements.
