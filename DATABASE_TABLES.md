# ILRS Database Tables Guide

## Complete Database Schema

This document shows all tables that will be created in your MySQL/XAMPP database.

## Django Core Tables

### 1. django_migrations
- Tracks migration history
- Fields: id, app, name, applied

### 2. django_content_type
- Content types for permissions
- Fields: id, app_label, model

### 3. auth_permission
- System permissions
- Fields: id, name, content_type_id, codename

### 4. auth_group
- User groups
- Fields: id, name

### 5. auth_group_permissions
- Group permissions mapping
- Fields: id, group_id, permission_id

### 6. auth_user
- User accounts
- Fields: id, password, last_login, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined

### 7. auth_user_groups
- User group memberships
- Fields: id, user_id, group_id

### 8. auth_user_user_permissions
- User permissions
- Fields: id, user_id, permission_id

### 9. django_session
- User sessions
- Fields: session_key, session_data, expire_date

### 10. django_admin_log
- Admin action logs
- Fields: id, action_time, user_id, content_type_id, object_id, object_repr, action_flag, change_message

## ILRS Application Tables

### Authentication App Tables

### 11. authentication_userprofile
- Extended user profile information
- Fields: id, user_id, phone_number, address, date_of_birth, gender, aadhaar_number, pan_number, user_type, is_verified, created_at, updated_at

### 12. authentication_nominee
- Nominee information for land owners
- Fields: id, user_id, name, relationship, phone_number, aadhaar_number, is_primary, created_at, updated_at

### Land Registry App Tables

### 13. land_registry_village
- Village information
- Fields: id, name, taluk_id, district_id, state_id, pincode, created_at, updated_at

### 14. land_registry_taluk
- Taluk information
- Fields: id, name, district_id, state_id, created_at, updated_at

### 15. land_registry_district
- District information
- Fields: id, name, state_id, created_at, updated_at

### 16. land_registry_state
- State information
- Fields: id, name, code, created_at, updated_at

### 17. land_registry_surveynumber
- Survey number information
- Fields: id, number, village_id, created_at, updated_at

### 18. land_registry_landparcel
- Main land parcel information
- Fields: id, ulpid, survey_number_id, parcel_number, area, area_unit, current_owner_id, is_active, is_blocked, verification_level, status, created_at, updated_at, last_mutation_date

### 19. land_registry_landownershiphistory
- Historical ownership records
- Fields: id, land_parcel_id, previous_owner_id, new_owner_id, transaction_status, description, amount, created_date, expiry_date, creditor, reference_number, is_active, is_cleared, cleared_date, supporting_document, created_by_id, created_at

### 20. land_registry_landencumbrance
- Encumbrance records
- Fields: id, land_parcel_id, encumbrance_type, description, amount, created_date, expiry_date, creditor, reference_number, is_active, is_cleared, cleared_date, supporting_document, created_by_id, created_at

### 21. land_registry_landtaxrecord
- Tax payment records
- Fields: id, land_parcel_id, tax_year, tax_type, amount_paid, due_date, paid_date, receipt_number, is_paid, created_by_id, created_at

### 22. land_registry_landmutationrequest
- Mutation/transfer requests
- Fields: id, land_parcel_id, requested_by_id, current_owner_id, proposed_owner_id, mutation_type, status, request_date, approved_date, approved_by_id, remarks, created_at, updated_at

### Workflows App Tables

### 23. workflows_assisteddigitizationrequest
- Digitization assistance requests
- Fields: id, land_parcel_id, requested_by_id, assigned_to_id, request_type, status, priority, request_date, completion_date, overall_status, tahsildar_verification_status, vro_verification_status, blocking_type, created_at, updated_at

### 24. workflows_mutationrequest
- Land mutation requests
- Fields: id, land_parcel_id, applicant_id, current_owner_id, proposed_owner_id, mutation_type, status, priority, request_date, verification_date, approval_date, final_approval_status, created_at, updated_at

### 25. workflows_mutationrequestdocument
- Documents for mutation requests
- Fields: id, mutation_request_id, document_type, document_file, uploaded_by_id, uploaded_at, is_verified, verified_by_id, verified_at

### 26. workflows_workflowtask
- Workflow tasks
- Fields: id, workflow_type, related_object_type, related_object_id, assigned_to_id, status, priority, due_date, completed_date, created_by_id, created_at, updated_at

### 27. workflows_workflowcomment
- Comments on workflow tasks
- Fields: id, task_id, user_id, comment, created_at, updated_at

### 28. workflows_workflowattachment
- Attachments for workflow tasks
- Fields: id, task_id, file, filename, uploaded_by_id, uploaded_at

### AI Engine App Tables

### 29. ai_engine_predictionmodel
- ML prediction models
- Fields: id, name, model_type, version, description, is_active, is_production, accuracy_score, created_at, updated_at

### 30. ai_engine_modelprediction
- Individual model predictions
- Fields: id, model_id, prediction_type, input_data, prediction_result, confidence_score, related_user_id, context_data, created_at

### 31. ai_engine_fraudriskassessment
- Fraud risk assessments
- Fields: id, assessment_type, related_object_type, related_object_id, risk_score, risk_level, factors, triggered_by_id, created_at, updated_at

### 32. ai_engine_documentanalysis
- Document analysis results
- Fields: id, document_id, document_type, is_fake_suspected, fake_probability, confidence_score, analysis_details, created_at, updated_at

### 33. ai_engine_anomalydetection
- Anomaly detection results
- Fields: id, anomaly_type, related_object_type, related_object_id, severity, description, detected_at, resolved_at, created_at, updated_at

### 34. ai_engine_learningfeedback
- Feedback for model improvement
- Fields: id, model_id, prediction_id, feedback_type, correct_prediction, user_feedback, created_by_id, created_at

### Alerts App Tables

### 35. alerts_alert
- System alerts
- Fields: id, recipient_id, alert_type, alert_category, message, context_data, is_read, read_at, created_at, updated_at

### 36. alerts_alerttemplate
- Alert templates
- Fields: id, name, alert_type, subject_template, message_template, is_active, created_at, updated_at

### 37. alerts_smslog
- SMS sending logs
- Fields: id, phone_number, message, status, sent_at, delivered_at, error_message, created_at

### 38. alerts_emaillog
- Email sending logs
- Fields: id, recipient_email, subject, message, status, sent_at, delivered_at, error_message, created_at

### 39. alerts_ivrsession
- IVR session logs
- Fields: id, phone_number, session_data, duration, status, start_time, end_time, created_at

### 40. alerts_ussdsession
- USSD session logs
- Fields: id, phone_number, session_data, status, start_time, end_time, created_at

### 41. alerts_alertlog
- General alert logs
- Fields: id, alert_type, recipient_type, recipient_id, message, metadata, status, created_at

## Setup Instructions

### For XAMPP MySQL:

1. **Start XAMPP Control Panel**
2. **Start Apache and MySQL services**
3. **Open phpMyAdmin**: http://localhost/phpmyadmin/
4. **Run SQL commands**:

```sql
-- Create database
CREATE DATABASE ilrs_land_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create user
CREATE USER 'ilrs_user'@'localhost' IDENTIFIED BY 'ilrs123';

-- Grant privileges
GRANT ALL PRIVILEGES ON ilrs_land_db.* TO 'ilrs_user'@'localhost';

-- Apply changes
FLUSH PRIVILEGES;
```

5. **Update Django settings** to use MySQL (already configured in db_config.py)
6. **Run migrations**: `py manage.py migrate`

### For SQLite (Default):
- No setup required
- Database file: `db.sqlite3` in project root
- Run: `py manage.py migrate`

## Foreign Key Issues (MySQL)

If you encounter foreign key constraint errors in MySQL:

1. **Check table creation order** - Django handles this automatically
2. **Ensure InnoDB engine** - Default in modern MySQL
3. **Check field types** - Make sure referenced fields have same type
4. **Use SQLite for development** - Easier setup, no foreign key issues

## Production Deployment

For production with MySQL:

1. **Use proper MySQL server** (not XAMPP)
2. **Configure connection pooling**
3. **Set up backups**
4. **Use environment variables** for credentials
5. **Enable SSL** for database connections
