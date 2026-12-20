# LIMBS – Laboratory Information & Mouse Biology System

### Cloud-Based Laboratory Mouse Registration and Research Record Management

**LIMBS** is a cloud-based laboratory research management portal designed to organize laboratory mouse registration, daily research observations, experimental records, and mouse-wise research histories using Amazon Web Services (AWS).

It combines a web-based dashboard, serverless backend, cloud database, authentication interface, spreadsheet imports, and barcode-based identification into one centralized platform.

---

## 1. Project Overview

Laboratories generate research information every day, including mouse registration details, experiment IDs, protocols, doses, treatments, observations, and results.

Managing this information through separate spreadsheets and manual documents can make it difficult to retrieve complete research histories and maintain organized records.

LIMBS addresses this problem by providing a centralized digital system where researchers can:

- Register and manage laboratory mice.
- Maintain daily research records.
- View complete mouse-wise research histories.
- Import existing research data using Excel and CSV files.
- Generate Code 128 barcodes for mouse identification.
- Scan barcodes to access mouse information.
- Monitor laboratory data through a centralized dashboard.

The application uses AWS Lambda for serverless backend processing and Amazon DynamoDB for cloud data storage.

## 2. Problem Statement

Traditional laboratory record management often depends on manual registers, spreadsheets, and separate documentation.

This can result in:

- Difficulty finding an individual mouse's complete research history.
- Repeated manual data entry.
- Scattered experimental information.
- Time-consuming record retrieval.
- Difficulty managing large numbers of research records.
- Identification challenges when multiple mice are involved in experiments.

**LIMBS aims to make laboratory record management more centralized, searchable, organized, and accessible.**

## 3. Project Objectives

1. Develop a centralized laboratory mouse registration system.
2. Maintain structured daily research observations and experimental records.
3. Store laboratory information in a cloud database.
4. Automate backend operations using AWS Lambda.
5. Support bulk data import from Excel and CSV.
6. Generate and scan barcode-based mouse identifiers.
7. Provide a dashboard for monitoring research activity.
8. Integrate Amazon Cognito for the user sign-in experience.

## 4. Key Features

### 4.1 Dashboard

The dashboard provides an overview of laboratory data, including:

- Total registered mice.
- Total research records loaded.
- Active mouse count.
- API connection status.
- Recently registered mice.
- Latest research records.

### 4.2 Mouse Registration

Researchers can register individual mice with information such as:

- Mouse ID.
- Mouse name.
- Experiment ID.
- Research protocol.
- Mouse status.

The backend checks whether a Mouse ID already exists and prevents duplicate registration.

### 4.3 Daily Research Record Management

Researchers can add research observations associated with a registered mouse.

Record information includes:

- Mouse ID.
- Research date.
- Experiment ID.
- Protocol.
- Dose or treatment.
- Observation.
- Result.

Every research record receives a unique record identifier and a creation timestamp.

### 4.4 Excel and CSV Import

LIMBS supports importing existing laboratory data.

Supported formats:

- `.xlsx`
- `.xls`
- `.csv`

Excel workbooks support the following worksheets:

**MICE**

| Column | Description |
|---|---|
| mouse_id | Required mouse identifier |
| name | Mouse name |
| experiment_id | Experiment identifier |
| protocol | Research protocol |
| status | Mouse status |

**DAILY_RECORDS**

| Column | Description |
|---|---|
| mouse_id | Required mouse identifier |
| date | Required research date |
| experiment_id | Experiment identifier |
| protocol | Research protocol |
| dose | Dose or treatment |
| observation | Research observation |
| result | Research result |

CSV imports support daily research records.

Additional import capabilities:

- Preview spreadsheet data before importing.
- Validate required fields.
- Import mouse profiles and research records.
- Process records in batches of up to 100.
- Report imported, duplicate, and invalid records.
- Download a spreadsheet template.

### 4.5 Mouse Research History

Researchers can access a mouse's profile and associated research records using its Mouse ID.

The history includes:

- Mouse registration information.
- Experiment and protocol details.
- Daily observations.
- Dose and treatment information.
- Research results.
- Record creation timestamps.

### 4.6 Barcode Generation and Scanning

LIMBS supports Code 128 barcode generation using the Mouse ID.

**Barcode generation**
- Generates a barcode for an individual mouse.
- Displays a printable identification label.
- Uses the Mouse ID as the barcode value.

**Barcode scanning**
- Uses the device camera to scan barcodes.
- Extracts the Mouse ID.
- Allows the corresponding mouse profile and history to be accessed.

Camera scanning requires HTTPS and user permission.

---

## 5. Technology Stack

| Technology / Service | Purpose |
|---|---|
| HTML5 | Frontend structure |
| CSS3 | Responsive user interface |
| JavaScript | Frontend functionality and API communication |
| AWS Lambda | Serverless backend processing |
| Amazon DynamoDB | Cloud database |
| Amazon Cognito | User sign-in and authentication flow |
| AWS Lambda Function URL | HTTP communication with backend |
| Netlify | Frontend hosting |
| Python | Backend programming language |
| Boto3 | AWS SDK for Python |
| SheetJS | Excel and spreadsheet processing |
| JsBarcode | Code 128 barcode generation |
| html5-qrcode | Camera-based barcode scanning |

---

## 6. AWS Cloud Architecture

LIMBS uses a serverless architecture to process laboratory data and store it in AWS.

```text
                 RESEARCHER
                     |
                     v
              LIMBS WEB PORTAL
               HTML / CSS / JS
                     |
          +----------+----------+
          |                     |
          v                     v
    AMAZON COGNITO        NETLIFY HOSTING
    Sign-in Flow          Frontend Hosting
                                |
                                v
                       AWS LAMBDA FUNCTION URL
                                |
                                v
                         AWS LAMBDA FUNCTION
                            Python + Boto3
                                |
                     +----------+----------+
                     |                     |
                     v                     v
                 MICE TABLE          DAILY_RECORDS
                     |                     |
                     +----------+----------+
                                |
                                v
                         AMAZON DYNAMODB
```

### AWS Services Used

**Amazon Cognito**

Provides the user sign-in flow using OAuth 2.0 Authorization Code with PKCE.

**AWS Lambda**

Runs the Python backend without requiring a continuously running server. It handles mouse registration, research record creation, bulk imports, dashboard statistics, and history retrieval.

**Amazon DynamoDB**

Stores mouse profiles and daily research records in two separate tables.

**AWS Lambda Function URL**

Provides an HTTP endpoint through which the frontend communicates with the Lambda backend.

**Netlify**

Hosts the static frontend of the LIMBS application.

---

## 7. Backend Implementation

The backend is implemented in Python using Boto3.

The Lambda function uses two DynamoDB tables:

### MICE

Stores mouse registration information.

| Attribute | Purpose |
|---|---|
| mouse_id | Mouse identifier and partition key |
| name | Mouse name |
| experiment_id | Experiment identifier |
| protocol | Research protocol |
| status | Current mouse status |
| created_at | Registration timestamp |

### DAILY_RECORDS

Stores daily research observations.

| Attribute | Purpose |
|---|---|
| mouse_id | Mouse identifier and partition key |
| record_id | Unique research record identifier and sort key |
| date | Research date |
| experiment_id | Experiment identifier |
| protocol | Research protocol |
| dose | Dose or treatment |
| observation | Research observation |
| result | Research result |
| created_at | Record creation timestamp |

The `DAILY_RECORDS` table uses `mouse_id` as its partition key and `record_id` as its sort key, as required by the backend's mouse-history query.

### Backend Capabilities

- Automatic UTC timestamps.
- Unique research record ID generation.
- Duplicate mouse ID prevention.
- Input validation for required fields.
- Mouse existence checks before saving research records.
- DynamoDB pagination when scanning records.
- Batch import support.
- Error reporting for invalid or duplicate mouse registrations.

---

## 8. API Endpoints

The Python Lambda function implements the following HTTP routes:

| HTTP Method | Endpoint | Functionality |
|---|---|---|
| POST | `/mice` | Register a mouse |
| GET | `/mice` | Retrieve all registered mice |
| POST | `/mice/bulk` | Bulk import mouse profiles |
| POST | `/records` | Add a daily research record |
| GET | `/records` | Retrieve research records |
| POST | `/records/bulk` | Bulk import research records |
| GET | `/dashboard` | Retrieve dashboard statistics |
| GET | `/mice/{mouse_id}` | Retrieve mouse profile and research history |
| OPTIONS | All routes | Handle preflight requests |

### Example API Response

A successful mouse registration returns a response similar to:

```json
{
  "message": "Mouse registered successfully",
  "mouse": {
    "mouse_id": "M001",
    "name": "Sample Mouse",
    "experiment_id": "EXP001",
    "protocol": "Research Protocol A",
    "status": "Active"
  }
}
```

The example uses demonstration data, not actual laboratory information.

---

## 9. Project Setup and Deployment

### Prerequisites

- Python 3.x.
- AWS account.
- Amazon DynamoDB tables.
- AWS Lambda function.
- Lambda Function URL.
- Amazon Cognito User Pool and app client.
- Netlify account.
- Git and GitHub.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd LIMBS-Research-Portal
```

### Step 2: Configure DynamoDB

Create two DynamoDB tables with the following primary key configurations:

**MICE**
- Partition key: `mouse_id`
- Type: String

**DAILY_RECORDS**
- Partition key: `mouse_id`
- Type: String
- Sort key: `record_id`
- Type: String

### Step 3: Configure the Lambda Function

Create a Python Lambda function and upload `lambda_function.py`.

The backend uses:

```python
import boto3
from boto3.dynamodb.conditions import Key
```

Boto3 is available in the standard AWS Lambda Python runtime.

Configure the Lambda execution role with appropriate DynamoDB permissions for the two tables.

Required operations include:
- `GetItem`
- `PutItem`
- `Scan`
- `Query`
- `BatchWriteItem`

Create a Lambda Function URL and configure its CORS settings for the frontend origin.

### Step 4: Configure Frontend Settings

Open the frontend `index.html` and configure its API and Cognito settings.

```javascript
const CONFIG = {
  apiBase: "YOUR_LAMBDA_FUNCTION_URL",
  cognitoDomain: "YOUR_COGNITO_DOMAIN",
  clientId: "YOUR_COGNITO_APP_CLIENT_ID",
  redirectUri: "YOUR_FRONTEND_HTTPS_URL"
};
```

Configure the Cognito callback URL, sign-out URL, and OAuth scopes consistently with the frontend.

### Step 5: Deploy the Frontend

1. Open Netlify.
2. Connect the GitHub repository or upload the frontend files.
3. Select the frontend directory as the publish directory.
4. Deploy the website.
5. Add the deployed HTTPS URL to the Cognito callback and sign-out URL configuration.

---

## 10. Security and Current Limitations

Security is important because laboratory research records may contain sensitive information.

The current implementation includes a Cognito sign-in flow on the frontend. However, the supplied Lambda function does not yet validate Cognito JWT tokens before processing API requests.

The current Lambda response helper also does not add the configured CORS origin to response headers, and the `ALLOWED_ORIGIN` variable is currently not used.

Before using real or sensitive laboratory data, the following improvements are required:

- Implement server-side Cognito JWT validation.
- Enforce authenticated and authorized API requests.
- Configure CORS response headers and Lambda Function URL CORS settings correctly.
- Apply least-privilege IAM permissions.
- Validate and sanitize incoming request data.
- Avoid exposing internal exception details in public API responses.
- Add appropriate monitoring and audit logging.

**Current project status:** The authentication interface and backend API are implemented, but API-level Cognito authorization and complete CORS handling still require improvement. The current deployment should be treated as a demonstration environment rather than a production-secure laboratory system.

---

## 11. Future Enhancements

- Complete server-side Cognito authentication and authorization.
- Role-based access for researchers and administrators.
- Advanced research analytics and graphical reports.
- Export research records to PDF and Excel.
- Automated database backups.
- Research activity audit logs.
- Improved search and filtering.
- Cloud storage for approved research attachments.
- Additional barcode and laboratory equipment integrations.

---

## 12. Project Impact

LIMBS aims to simplify the organization and retrieval of laboratory mouse research information.

By bringing mouse registration, research observations, treatment records, spreadsheet imports, and barcode-based identification together, the system can reduce dependence on scattered manual records and make research histories easier to access.

Its serverless AWS architecture also provides a foundation for extending the system as laboratory data requirements grow.

---

## 13. Individual Contribution

**Project Development: Individual / Solo Project**

I independently worked on the design and development of LIMBS, including:

- Designing and developing the web-based frontend.
- Implementing the mouse registration and research record modules.
- Developing the Python backend using AWS Lambda.
- Integrating Amazon DynamoDB for cloud data storage.
- Implementing API endpoints using Boto3.
- Developing Excel and CSV bulk import functionality.
- Implementing mouse history retrieval and dashboard statistics.
- Integrating the Cognito sign-in flow.
- Implementing barcode generation and camera scanning.
- Configuring the cloud-based application deployment.

---

## 14. Repository Structure

The following is a suggested structure. Update filenames to match the files actually committed to GitHub.

```text
LIMBS-Research-Portal/
│
├── frontend/
│   └── index.html
│
├── backend/
│   └── lambda_function.py
│
├── screenshots/
│   ├── dashboard.png
│   ├── mouse-registration.png
│   ├── research-records.png
│   └── barcode-scanner.png
│
├── README.md
└── .gitignore
```

---

## 15. Demo and Screenshots

Add screenshots of the actual running application to the `screenshots/` directory and display them here.

Suggested screenshots:

1. Dashboard showing laboratory statistics.
2. Mouse registration interface.
3. Research record entry interface.
4. Mouse-wise research history.
5. Excel/CSV import interface.
6. Barcode generation and scanning interface.
7. Cognito sign-in screen.

---

## 16. Project Information

| Field | Details |
|---|---|
| Project | LIMBS |
| Full Name | Laboratory Information & Mouse Biology System |
| Category | AWS Cloud Computing / Research Management |
| Development | Individual Project |
| Backend | Python, AWS Lambda |
| Database | Amazon DynamoDB |
| Authentication Interface | Amazon Cognito |
| Frontend Hosting | Netlify |
| Cloud Platform | Amazon Web Services |

---

**LIMBS – Making laboratory research records more organized, accessible, and digitally manageable.**
