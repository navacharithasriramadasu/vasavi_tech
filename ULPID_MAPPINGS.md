# 📍 ULPID MAPPINGS FOR SMS ALERTS

## ✅ CURRENT LAND PARCELS AND MOBILE NUMBER MAPPINGS

### Available Test ULPIDs:

| ULPID | Owner Mobile | Owner Name | Nominee Mobile | Nominee Name | Status |
|-------|-------------|------------|---------------|-------------|---------|
| **TS-2023-RR-CHV-001-001** | **8341590704** | Owner | None | None | Active |
| **TS-2023-RR-CHV-001-002** | **8341590704** | Owner | None | None | Active |

## 📱 SMS ALERT RECIPIENTS FOR BLOCKING

When VRO blocks any of these ULPIDs, SMS alerts will be sent to:

### For ULPID: TS-2023-RR-CHV-001-001
- **Owner SMS**: 8341590704 📱
  - Message: "🚫 Record blocking proposed on your land (ULPID TS-2023-RR-CHV-001-001)..."

### For ULPID: TS-2023-RR-CHV-001-002  
- **Owner SMS**: 8341590704 📱
  - Message: "🚫 Record blocking proposed on your land (ULPID TS-2023-RR-CHV-001-002)..."

### Additional SMS Recipients (Always Notified):
- **Tahsildar SMS**: 9876543212 📱
  - Message: "📋 APPROVAL REQUIRED: Land blocking proposed..."

## 🎯 TESTING INSTRUCTIONS

### 1. Login as VRO
- **URL**: http://127.0.0.1:8001/login/
- **Mobile**: 9876543211
- **Password**: password123

### 2. Go to VRO Dashboard
- **URL**: http://127.0.0.1:8001/vro/

### 3. Test Blocking
- Click "🚫 New Blocking"
- Enter ULPID: `TS-2023-RR-CHV-001-001` or `TS-2023-RR-CHV-001-002`
- Fill reason and justification
- Submit

### 4. Verify SMS Alerts
- **Owner (8341590704)** should receive: "🚫 Record blocking proposed..."
- **Tahsildar (9876543212)** should receive: "📋 APPROVAL REQUIRED..."

## 📋 COMPLETE MOBILE NUMBER DIRECTORY

| Role | Mobile Number | Name | Receives Alerts For |
|------|--------------|------|-------------------|
| **Owner** | **8341590704** | Owner | All ULPIDs (blocking, mutation, digitization) |
| **Nominee** | **7093211385** | Nominee | All ULPIDs (when nominee relationship exists) |
| **Tahsildar** | **9876543212** | Tahsildar Officer | All blocking approvals |
| **VRO** | **9876543211** | VRO Officer | Initiates blocking |
| **Admin** | **7330607932** | Admin Testing | System notifications |

## 🔄 ALERT WORKFLOW

1. **VRO blocks ULPID** → Creates BlockingRequest
2. **System sends SMS** to Owner (8341590704) with ACKNOWLEDGE/CONTEST options
3. **System sends SMS** to Tahsildar (9876543212) with APPROVAL/REJECT options
4. **Web notifications** appear on Owner, Nominee, and Tahsildar dashboards
5. **Complete audit trail** maintained in AlertLog

## 🚀 READY FOR TESTING

The blocking system is ready with these ULPID mappings:

- **TS-2023-RR-CHV-001-001** → Owner gets SMS on 8341590704
- **TS-2023-RR-CHV-001-002** → Owner gets SMS on 8341590704

**Use these exact ULPIDs in the VRO dashboard to test the complete SMS alert workflow!**
