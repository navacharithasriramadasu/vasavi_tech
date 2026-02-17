# Intelligent Land Registry System (ILRS)

## Overview

The Intelligent Land Registry System (ILRS) is a production-grade Django application designed for Indian state governments to prevent land fraud and ensure transparent land record management with feature phone support.

## Features

### Core Functionality
- **Fraud Prevention**: AI-powered risk assessment and anomaly detection
- **Dual Authorization**: Owner + nominee consent required for all land transactions
- **Feature Phone Support**: SMS, IVR, USSD communication for non-smartphone users
- **Immutable Audit Logging**: Complete audit trail stored in MongoDB
- **Real-time Alerts**: Mandatory alerts for all land record changes
- **Document Verification**: AI-powered fake document detection using OCR
- **Jurisdiction-based Access**: Role-based access control with geographic boundaries

## Technology Stack

### Backend
- **Python 3.x**
- **Django 4.2.7**
- **Django REST Framework 3.14.0**
- **MySQL** - Land and user data
- **MongoDB** - Immutable audit logs

### Frontend
- **HTML5**
- **CSS3**
- **JavaScript** (vanilla JS, no frameworks)

### Database & Storage
- **MySQL** - Primary database
- **MongoDB** - Audit logs
- **Redis** - Caching and sessions
- **File Storage** - Documents and media

### AI/ML
- **OpenCV** - Image processing
- **Tesseract OCR** - Text extraction
- **Scikit-learn** - Machine learning models
- **Explainable AI** - Decision support only

### Async & Communication
- **Celery** - Background tasks
- **Redis** - Message broker
- **SMS/IVR/USSD** - Feature phone support

### Security
- **AES Encryption** - Sensitive field encryption
- **Hash-based IP logging**
- **JWT Authentication** - Secure token-based auth
- **RBAC** - Role-based access control

### Deployment
- **Docker** - Containerization
- **Gunicorn** - WSGI server
- **Nginx** - Reverse proxy

## Quick Start

### Prerequisites
- Python 3.9+
- MySQL 8.0+
- MongoDB 5.0+
- Redis 6.0+
- Docker & Docker Compose

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ilrs
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Run database migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Create superuser:
```bash
python manage.py createsuperuser
```

6. Start the application:
```bash
python manage.py runserver
```

## Configuration

### Environment Variables (.env)
```bash
# Database Configuration
DB_NAME=ilrs_land_db
DB_USER=ilrs_user
DB_PASSWORD=secure_password
DB_HOST=localhost
DB_PORT=3306

# MongoDB Configuration
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DB=ilrs_audit_logs

# Security
DJANGO_SECRET_KEY=your-secret-key-here
ENCRYPTION_KEY=your-encryption-key-here

# Alert Gateways
SMS_GATEWAY_URL=https://mock-sms-gov.in/api/send
IVR_GATEWAY_URL=https://mock-ivr-gov.in/api/call
USSD_GATEWAY_URL=https://mock-ussd-gov.in/api/session

# Government APIs
AADHAAR_VALIDATION_URL=https://mock-aadhaar-gov.in/api/validate
```

## Architecture

### System Components

1. **Authentication Module**
- User management with role-based permissions
- Mobile verification with OTP
- Nominee management
- Feature phone detection
- Session management

2. **Land Registry Module**
- ULPID generation
- Land parcel management
- Geographic information
- Ownership tracking
- Document management

3. **Workflow Engine**
- Assisted digitization
- Mutation workflow
- Record blocking/freezing
- Approval chains

4. **Alert Engine**
- Multi-channel communication
- Template-based messaging
- Delivery tracking
- Feature phone optimization

5. **AI Engine**
- Fraud risk assessment
- Document fake detection
- Anomaly detection
- Model management
- Learning feedback

6. **Audit System**
- Immutable logging
- Real-time monitoring
- Compliance reporting
- Data retention policies

## API Endpoints

### Authentication
- `/api/auth/register/` - User registration
- `/api/auth/login/` - User login
- `/api/auth/verify-otp/` - OTP verification
- `/api/auth/logout/` - User logout
- `/api/auth/change-password/` - Password change

### Land Registry
- `/api/land/parcels/` - List land parcels
- `/api/land/parcels/<ulpid>/` - Get land parcel details
- `/api/land/search/` - Search land parcels
- `/api/land/my-parcels/` - User's land parcels

### Workflows
- `/api/workflows/digitization/` - Assisted digitization
- `/api/workflows/mutations/` - Mutation requests
- `/api/workflows/blocking/` - Record blocking requests

### Alerts
- `/api/alerts/templates/` - Alert templates
- `/api/alerts/logs/` - Alert logs
- `/api/alerts/preferences/` - User preferences
- `/api/alerts/statistics/` - Alert statistics

### AI Engine
- `/api/ai/fraud-assessments/` - Fraud risk assessments
- `/api/ai/document-analyses/` - Document analyses
- `/api/ai/anomalies/` - Anomaly detections
- `/api/ai/models/` - AI models

### Audit
- `/api/audit/logs/` - Audit logs
- `/api/audit/statistics/` - System statistics
- `/api/audit/compliance/` - Compliance reports
- `/api/audit/export/` - Export audit logs

## Security Features

### Authentication
- Mobile number verification
- OTP-based authentication
- Session management
- Failed login lockout
- Password policies
- IP-based monitoring

### Data Protection
- Field-level encryption
- Hash-based IP logging
- Data retention policies
- GDPR compliance

### Audit Trail
- Immutable logging
- Complete action tracking
- Correlation tracking
- Compliance reporting

### AI Security
- Explainable AI decisions
- Human-in-the-loop approach
- Risk-based access control

## Feature Phone Support

### SMS Integration
- Transaction alerts
- Consent requests
- Status notifications
- Multi-language support

### IVR System
- Interactive voice menus
- Consent collection
- Status inquiries
- Emergency notifications

### USSD System
- Menu navigation
- Data entry
- Consent confirmation
- Status checking

## Compliance Features

### Legal Compliance
- Data retention (7 years for audit logs)
- Legal hold functionality
- Compliance reporting
- Audit trail integrity
- Access control enforcement

## Monitoring & Analytics

### Real-time Monitoring
- Risk score calculations
- Anomaly detection
- Performance metrics
- System health checks

### Reporting
- Compliance dashboards
- Risk assessment reports
- Audit trail reports
- Activity summaries

## Deployment

### Docker Configuration
- Multi-stage builds
- Environment isolation
- Service orchestration
- Health checks

### Production Setup
- Load balancing
- SSL/TLS termination
- Security headers
- Monitoring integration

## Testing

### Unit Tests
- Model validation
- API testing
- Security testing
- Performance testing

### Documentation
- API documentation
- Deployment guides
- User manuals
- Technical specifications

## Support

### Feature Phone Support
- Multi-language voice prompts
- Local language detection
- Error handling
- Accessibility features

This system is designed specifically for Indian government requirements and compliance with land registry regulations. All security measures are implemented to prevent fraud and ensure data integrity while providing accessibility to all citizens, including those using feature phones.
"# v_tech" 
"# v_tech" 
"# v_tech" 
