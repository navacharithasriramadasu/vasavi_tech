-- ILRS Database Creation Script
-- Complete SQL queries for database setup after user creation

-- Step 1: Create Database and User
CREATE DATABASE IF NOT EXISTS ilrs_land_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'ilrs_user'@'localhost' IDENTIFIED BY 'ilrs123';
GRANT ALL PRIVILEGES ON ilrs_land_db.* TO 'ilrs_user'@'localhost';
FLUSH PRIVILEGES;

USE ilrs_land_db;

-- Step 2: Django Core Tables
CREATE TABLE IF NOT EXISTS django_migrations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    app VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    applied DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS django_content_type (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    app_label VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    UNIQUE KEY django_content_type_app_label_model_76bd3d3b_uniq (app_label, model)
);

CREATE TABLE IF NOT EXISTS auth_permission (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    content_type_id INT NOT NULL,
    codename VARCHAR(100) NOT NULL,
    FOREIGN KEY (content_type_id) REFERENCES django_content_type(id)
);

CREATE TABLE IF NOT EXISTS auth_group (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS auth_group_permissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    group_id INT NOT NULL,
    permission_id INT NOT NULL,
    FOREIGN KEY (group_id) REFERENCES auth_group(id),
    FOREIGN KEY (permission_id) REFERENCES auth_permission(id),
    UNIQUE KEY auth_group_permissions_group_id_permission_id_0cd325b0_uniq (group_id, permission_id)
);

CREATE TABLE IF NOT EXISTS auth_user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    password VARCHAR(128) NOT NULL,
    last_login DATETIME(6),
    is_superuser TINYINT(1) NOT NULL,
    username VARCHAR(150) NOT NULL UNIQUE,
    first_name VARCHAR(150) NOT NULL,
    last_name VARCHAR(150) NOT NULL,
    email VARCHAR(254) NOT NULL,
    is_staff TINYINT(1) NOT NULL,
    is_active TINYINT(1) NOT NULL,
    date_joined DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS auth_user_groups (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    group_id INT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES auth_user(id),
    FOREIGN KEY (group_id) REFERENCES auth_group(id),
    UNIQUE KEY auth_user_groups_user_id_group_id_94350c0c_uniq (user_id, group_id)
);

CREATE TABLE IF NOT EXISTS auth_user_user_permissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    permission_id INT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES auth_user(id),
    FOREIGN KEY (permission_id) REFERENCES auth_permission(id),
    UNIQUE KEY auth_user_user_permissions_user_id_permission_id_14a6b632_uniq (user_id, permission_id)
);

CREATE TABLE IF NOT EXISTS django_session (
    session_key VARCHAR(40) NOT NULL PRIMARY KEY,
    session_data LONGTEXT NOT NULL,
    expire_date DATETIME(6) NOT NULL,
    KEY django_session_expire_date_a5c62663 (expire_date)
);

CREATE TABLE IF NOT EXISTS django_admin_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    action_time DATETIME(6) NOT NULL,
    user_id INT,
    content_type_id INT,
    object_id LONGTEXT,
    object_repr VARCHAR(200) NOT NULL,
    action_flag VARCHAR(10) NOT NULL,
    change_message LONGTEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES auth_user(id),
    FOREIGN KEY (content_type_id) REFERENCES django_content_type(id)
);

-- Step 3: Authentication App Tables
CREATE TABLE IF NOT EXISTS authentication_userprofile (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    phone_number VARCHAR(20),
    address TEXT,
    date_of_birth DATE,
    gender VARCHAR(10),
    aadhaar_number VARCHAR(12),
    pan_number VARCHAR(10),
    user_type VARCHAR(20) DEFAULT 'CITIZEN',
    is_verified TINYINT(1) DEFAULT 0,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (user_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS authentication_nominee (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    relationship VARCHAR(50),
    phone_number VARCHAR(20),
    aadhaar_number VARCHAR(12),
    is_primary TINYINT(1) DEFAULT 0,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (user_id) REFERENCES auth_user(id)
);

-- Step 4: Location Tables
CREATE TABLE IF NOT EXISTS land_registry_state (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(10),
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS land_registry_district (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    state_id INT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (state_id) REFERENCES land_registry_state(id)
);

CREATE TABLE IF NOT EXISTS land_registry_taluk (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    district_id INT NOT NULL,
    state_id INT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (district_id) REFERENCES land_registry_district(id),
    FOREIGN KEY (state_id) REFERENCES land_registry_state(id)
);

CREATE TABLE IF NOT EXISTS land_registry_village (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    taluk_id INT NOT NULL,
    district_id INT NOT NULL,
    state_id INT NOT NULL,
    pincode VARCHAR(6),
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (taluk_id) REFERENCES land_registry_taluk(id),
    FOREIGN KEY (district_id) REFERENCES land_registry_district(id),
    FOREIGN KEY (state_id) REFERENCES land_registry_state(id)
);

CREATE TABLE IF NOT EXISTS land_registry_surveynumber (
    id INT AUTO_INCREMENT PRIMARY KEY,
    number VARCHAR(50) NOT NULL,
    village_id INT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (village_id) REFERENCES land_registry_village(id),
    UNIQUE KEY land_registry_surveynumber_number_village_id_4b5c5c7e_uniq (number, village_id)
);

-- Step 5: Land Registry Core Tables
CREATE TABLE IF NOT EXISTS land_registry_landparcel (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ulpid VARCHAR(50) NOT NULL UNIQUE,
    survey_number_id INT NOT NULL,
    parcel_number VARCHAR(20) NOT NULL,
    area DECIMAL(10,2),
    area_unit VARCHAR(20) DEFAULT 'ACRES',
    current_owner_id INT NOT NULL,
    is_active TINYINT(1) DEFAULT 1,
    is_blocked TINYINT(1) DEFAULT 0,
    verification_level VARCHAR(20) DEFAULT 'PENDING',
    status VARCHAR(30) DEFAULT 'ACTIVE',
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    last_mutation_date DATE,
    FOREIGN KEY (survey_number_id) REFERENCES land_registry_surveynumber(id),
    FOREIGN KEY (current_owner_id) REFERENCES auth_user(id),
    UNIQUE KEY land_registry_landparcel_ulpid_4b5c5c7e_uniq (ulpid)
);

CREATE TABLE IF NOT EXISTS land_registry_landownershiphistory (
    id INT AUTO_INCREMENT PRIMARY KEY,
    land_parcel_id INT NOT NULL,
    previous_owner_id INT,
    new_owner_id INT NOT NULL,
    transaction_status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE',
    description TEXT,
    amount DECIMAL(15,2),
    created_date DATE NOT NULL,
    expiry_date DATE,
    creditor VARCHAR(200),
    reference_number VARCHAR(100),
    is_active TINYINT(1) DEFAULT 1,
    is_cleared TINYINT(1) DEFAULT 0,
    cleared_date DATE,
    supporting_document VARCHAR(255),
    created_by_id INT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    FOREIGN KEY (land_parcel_id) REFERENCES land_registry_landparcel(id),
    FOREIGN KEY (previous_owner_id) REFERENCES auth_user(id),
    FOREIGN KEY (new_owner_id) REFERENCES auth_user(id),
    FOREIGN KEY (created_by_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS land_registry_landencumbrance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    land_parcel_id INT NOT NULL,
    encumbrance_type VARCHAR(100) NOT NULL,
    description TEXT,
    amount DECIMAL(15,2),
    created_date DATE NOT NULL,
    expiry_date DATE,
    creditor VARCHAR(200),
    reference_number VARCHAR(100),
    is_active TINYINT(1) DEFAULT 1,
    is_cleared TINYINT(1) DEFAULT 0,
    cleared_date DATE,
    supporting_document VARCHAR(255),
    created_by_id INT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    FOREIGN KEY (land_parcel_id) REFERENCES land_registry_landparcel(id),
    FOREIGN KEY (created_by_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS land_registry_landtaxrecord (
    id INT AUTO_INCREMENT PRIMARY KEY,
    land_parcel_id INT NOT NULL,
    tax_year INT NOT NULL,
    tax_type VARCHAR(50) NOT NULL,
    amount_paid DECIMAL(15,2),
    due_date DATE,
    paid_date DATE,
    receipt_number VARCHAR(100),
    is_paid TINYINT(1) DEFAULT 0,
    created_by_id INT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    FOREIGN KEY (land_parcel_id) REFERENCES land_registry_landparcel(id),
    FOREIGN KEY (created_by_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS land_registry_landmutationrequest (
    id INT AUTO_INCREMENT PRIMARY KEY,
    land_parcel_id INT NOT NULL,
    requested_by_id INT NOT NULL,
    current_owner_id INT NOT NULL,
    proposed_owner_id INT NOT NULL,
    mutation_type VARCHAR(50) NOT NULL,
    status VARCHAR(30) DEFAULT 'PENDING',
    request_date DATE NOT NULL,
    approved_date DATE,
    approved_by_id INT,
    remarks TEXT,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (land_parcel_id) REFERENCES land_registry_landparcel(id),
    FOREIGN KEY (requested_by_id) REFERENCES auth_user(id),
    FOREIGN KEY (current_owner_id) REFERENCES auth_user(id),
    FOREIGN KEY (proposed_owner_id) REFERENCES auth_user(id),
    FOREIGN KEY (approved_by_id) REFERENCES auth_user(id)
);

-- Step 6: Workflows App Tables
CREATE TABLE IF NOT EXISTS workflows_assisteddigitizationrequest (
    id INT AUTO_INCREMENT PRIMARY KEY,
    land_parcel_id INT NOT NULL,
    requested_by_id INT NOT NULL,
    assigned_to_id INT,
    request_type VARCHAR(50) NOT NULL,
    status VARCHAR(30) DEFAULT 'PENDING',
    priority VARCHAR(20) DEFAULT 'MEDIUM',
    request_date DATE NOT NULL,
    completion_date DATE,
    overall_status VARCHAR(50) DEFAULT 'PENDING',
    tahsildar_verification_status VARCHAR(50) DEFAULT 'PENDING',
    vro_verification_status VARCHAR(50) DEFAULT 'PENDING',
    blocking_type VARCHAR(100),
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (land_parcel_id) REFERENCES land_registry_landparcel(id),
    FOREIGN KEY (requested_by_id) REFERENCES auth_user(id),
    FOREIGN KEY (assigned_to_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS workflows_mutationrequest (
    id INT AUTO_INCREMENT PRIMARY KEY,
    land_parcel_id INT NOT NULL,
    applicant_id INT NOT NULL,
    current_owner_id INT NOT NULL,
    proposed_owner_id INT NOT NULL,
    mutation_type VARCHAR(50) NOT NULL,
    status VARCHAR(30) DEFAULT 'PENDING',
    priority VARCHAR(20) DEFAULT 'MEDIUM',
    request_date DATE NOT NULL,
    verification_date DATE,
    approval_date DATE,
    final_approval_status VARCHAR(50) DEFAULT 'PENDING',
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (land_parcel_id) REFERENCES land_registry_landparcel(id),
    FOREIGN KEY (applicant_id) REFERENCES auth_user(id),
    FOREIGN KEY (current_owner_id) REFERENCES auth_user(id),
    FOREIGN KEY (proposed_owner_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS workflows_mutationrequestdocument (
    id INT AUTO_INCREMENT PRIMARY KEY,
    mutation_request_id INT NOT NULL,
    document_type VARCHAR(50) NOT NULL,
    document_file VARCHAR(255),
    uploaded_by_id INT NOT NULL,
    uploaded_at DATETIME(6) NOT NULL,
    is_verified TINYINT(1) DEFAULT 0,
    verified_by_id INT,
    verified_at DATETIME(6),
    FOREIGN KEY (mutation_request_id) REFERENCES workflows_mutationrequest(id),
    FOREIGN KEY (uploaded_by_id) REFERENCES auth_user(id),
    FOREIGN KEY (verified_by_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS workflows_workflowtask (
    id INT AUTO_INCREMENT PRIMARY KEY,
    workflow_type VARCHAR(50) NOT NULL,
    related_object_type VARCHAR(50) NOT NULL,
    related_object_id INT NOT NULL,
    assigned_to_id INT NOT NULL,
    status VARCHAR(30) DEFAULT 'PENDING',
    priority VARCHAR(20) DEFAULT 'MEDIUM',
    due_date DATE,
    completed_date DATE,
    created_by_id INT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (assigned_to_id) REFERENCES auth_user(id),
    FOREIGN KEY (created_by_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS workflows_workflowcomment (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_id INT NOT NULL,
    user_id INT NOT NULL,
    comment TEXT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (task_id) REFERENCES workflows_workflowtask(id),
    FOREIGN KEY (user_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS workflows_workflowattachment (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_id INT NOT NULL,
    file VARCHAR(255) NOT NULL,
    filename VARCHAR(255) NOT NULL,
    uploaded_by_id INT NOT NULL,
    uploaded_at DATETIME(6) NOT NULL,
    FOREIGN KEY (task_id) REFERENCES workflows_workflowtask(id),
    FOREIGN KEY (uploaded_by_id) REFERENCES auth_user(id)
);

-- Step 7: AI Engine Tables
CREATE TABLE IF NOT EXISTS ai_engine_predictionmodel (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    model_type VARCHAR(50) NOT NULL,
    version VARCHAR(20) NOT NULL,
    description TEXT,
    is_active TINYINT(1) DEFAULT 1,
    is_production TINYINT(1) DEFAULT 0,
    accuracy_score DECIMAL(5,4),
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS ai_engine_modelprediction (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_id INT NOT NULL,
    prediction_type VARCHAR(50) NOT NULL,
    input_data JSON,
    prediction_result JSON,
    confidence_score DECIMAL(5,4),
    related_user_id INT,
    context_data JSON,
    created_at DATETIME(6) NOT NULL,
    FOREIGN KEY (model_id) REFERENCES ai_engine_predictionmodel(id),
    FOREIGN KEY (related_user_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS ai_engine_fraudriskassessment (
    id INT AUTO_INCREMENT PRIMARY KEY,
    assessment_type VARCHAR(50) NOT NULL,
    related_object_type VARCHAR(50) NOT NULL,
    related_object_id INT NOT NULL,
    risk_score DECIMAL(5,4) NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    factors JSON,
    triggered_by_id INT,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (triggered_by_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS ai_engine_documentanalysis (
    id INT AUTO_INCREMENT PRIMARY KEY,
    document_id VARCHAR(100),
    document_type VARCHAR(50) NOT NULL,
    is_fake_suspected TINYINT(1) DEFAULT 0,
    fake_probability DECIMAL(5,4),
    confidence_score DECIMAL(5,4),
    analysis_details JSON,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS ai_engine_anomalydetection (
    id INT AUTO_INCREMENT PRIMARY KEY,
    anomaly_type VARCHAR(50) NOT NULL,
    related_object_type VARCHAR(50) NOT NULL,
    related_object_id INT NOT NULL,
    severity VARCHAR(20) NOT NULL,
    description TEXT,
    detected_at DATETIME(6) NOT NULL,
    resolved_at DATETIME(6),
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS ai_engine_learningfeedback (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_id INT NOT NULL,
    prediction_id INT,
    feedback_type VARCHAR(50) NOT NULL,
    correct_prediction TINYINT(1),
    user_feedback TEXT,
    created_by_id INT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    FOREIGN KEY (model_id) REFERENCES ai_engine_predictionmodel(id),
    FOREIGN KEY (prediction_id) REFERENCES ai_engine_modelprediction(id),
    FOREIGN KEY (created_by_id) REFERENCES auth_user(id)
);

-- Step 8: Alerts App Tables
CREATE TABLE IF NOT EXISTS alerts_alert (
    id INT AUTO_INCREMENT PRIMARY KEY,
    recipient_id INT NOT NULL,
    alert_type VARCHAR(50) NOT NULL,
    alert_category VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    context_data JSON,
    is_read TINYINT(1) DEFAULT 0,
    read_at DATETIME(6),
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    FOREIGN KEY (recipient_id) REFERENCES auth_user(id)
);

CREATE TABLE IF NOT EXISTS alerts_alerttemplate (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    alert_type VARCHAR(50) NOT NULL,
    subject_template VARCHAR(255),
    message_template TEXT NOT NULL,
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS alerts_smslog (
    id INT AUTO_INCREMENT PRIMARY KEY,
    phone_number VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'PENDING',
    sent_at DATETIME(6),
    delivered_at DATETIME(6),
    error_message TEXT,
    created_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS alerts_emaillog (
    id INT AUTO_INCREMENT PRIMARY KEY,
    recipient_email VARCHAR(254) NOT NULL,
    subject VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'PENDING',
    sent_at DATETIME(6),
    delivered_at DATETIME(6),
    error_message TEXT,
    created_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS alerts_ivrsession (
    id INT AUTO_INCREMENT PRIMARY KEY,
    phone_number VARCHAR(20) NOT NULL,
    session_data JSON,
    duration INT,
    status VARCHAR(20) DEFAULT 'ACTIVE',
    start_time DATETIME(6) NOT NULL,
    end_time DATETIME(6),
    created_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS alerts_ussdsession (
    id INT AUTO_INCREMENT PRIMARY KEY,
    phone_number VARCHAR(20) NOT NULL,
    session_data JSON,
    status VARCHAR(20) DEFAULT 'ACTIVE',
    start_time DATETIME(6) NOT NULL,
    end_time DATETIME(6),
    created_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS alerts_alertlog (
    id INT AUTO_INCREMENT PRIMARY KEY,
    alert_type VARCHAR(50) NOT NULL,
    recipient_type VARCHAR(20) NOT NULL,
    recipient_id INT,
    message TEXT NOT NULL,
    metadata JSON,
    status VARCHAR(20) DEFAULT 'PENDING',
    created_at DATETIME(6) NOT NULL
);

-- Step 9: Create Indexes for Performance
CREATE INDEX idx_land_parcel_owner ON land_registry_landparcel(current_owner_id);
CREATE INDEX idx_land_parcel_ulpid ON land_registry_landparcel(ulpid);
CREATE INDEX idx_ownership_history_parcel ON land_registry_landownershiphistory(land_parcel_id);
CREATE INDEX idx_ownership_history_dates ON land_registry_landownershiphistory(created_date, expiry_date);
CREATE INDEX idx_encumbrance_parcel ON land_registry_landencumbrance(land_parcel_id);
CREATE INDEX idx_tax_record_parcel ON land_registry_landtaxrecord(land_parcel_id);
CREATE INDEX idx_mutation_request_parcel ON land_registry_landmutationrequest(land_parcel_id);
CREATE INDEX idx_workflow_task_assigned ON workflows_workflowtask(assigned_to_id, status);
CREATE INDEX idx_alert_recipient ON alerts_alert(recipient_id, is_read);
CREATE INDEX idx_model_prediction_user ON ai_engine_modelprediction(related_user_id);

-- Step 10: Insert Default Data
INSERT INTO auth_user (username, first_name, last_name, email, password, is_staff, is_superuser, is_active, date_joined) 
VALUES ('admin', 'System', 'Administrator', 'admin@ilrs.gov', 'pbkdf2_sha256$600000$abcdefghijklmnop', 1, 1, 1, NOW())
ON DUPLICATE KEY UPDATE username = username;

-- Create basic permissions and groups will be handled by Django migrations

COMMIT;
