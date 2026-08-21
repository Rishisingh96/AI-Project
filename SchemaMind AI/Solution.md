Bhai, agar tum **sirf CSV Cleaner** banaoge to 2–3 din mein complete ho jayega. Lekin jo idea tumne bataya hai, **ye actually ek Enterprise Data Migration Platform hai**.

Main isse **micro-module architecture** mein banaunga. Iska fayda ye hoga ki future mein Shopify ke alawa Amazon, WooCommerce, Magento, Flipkart ke liye bhi reuse kar paoge.

---

# Final Backend Architecture

```text
backend/
│
├── app/
│
├── api/
│   ├── upload.py
│   ├── compare.py
│   ├── validation.py
│   ├── transform.py
│   ├── report.py
│   ├── export.py
│   └── settings.py
│
├── core/
│   ├── config.py
│   ├── database.py
│   ├── logger.py
│   ├── constants.py
│   └── exceptions.py
│
├── models/
│   ├── job.py
│   ├── uploaded_file.py
│   ├── header_mapping.py
│   ├── validation_issue.py
│   ├── transformation_log.py
│   └── qa_report.py
│
├── schemas/
│   ├── upload_schema.py
│   ├── compare_schema.py
│   ├── validation_schema.py
│   ├── report_schema.py
│   └── export_schema.py
│
├── services/
│   ├── upload_service.py
│   ├── compare_service.py
│   ├── validation_service.py
│   ├── transform_service.py
│   ├── duplicate_service.py
│   ├── sku_service.py
│   ├── report_service.py
│   └── export_service.py
│
├── engines/
│   ├── schema_engine.py
│   ├── validation_engine.py
│   ├── duplicate_engine.py
│   ├── transformation_engine.py
│   ├── ai_mapping_engine.py
│   ├── qa_engine.py
│   └── export_engine.py
│
├── utils/
│   ├── csv_reader.py
│   ├── excel_reader.py
│   ├── csv_writer.py
│   ├── fuzzy_match.py
│   ├── sku_generator.py
│   ├── file_hash.py
│   └── helpers.py
│
├── uploads/
│
├── outputs/
│
├── reports/
│
├── mapping/
│   ├── mapping.json
│   └── synonym.json
│
├── main.py
│
├── requirements.txt
│
└── .env
```

---

# Project Flow

```
Frontend

↓

Upload Files

↓

Upload API

↓

Read CSV

↓

Schema Compare

↓

Header Report

↓

Validation

↓

Duplicate Detection

↓

Transformation

↓

QA Report

↓

Export CSV

↓

Download
```

---

# Complete Flow

---

# STEP 1

## Upload Module

Responsible

```
upload.py
```

Service

```
upload_service.py
```

Engine

```
csv_reader.py
```

Input

```
Shopify.csv

Supplier.csv
```

Output

```
DataFrame
```

---

# STEP 2

## Header Compare Engine

Engine

```
schema_engine.py
```

Input

```
Shopify Header

Supplier Header
```

Output

```
Matched

Missing

Extra

Rename
```

---

Example

```
Handle

↓

Handle

Match
```

```
Price

↓

Variant Price

Rename
```

```
Status

↓

Missing
```

```
ABC

↓

Extra
```

---

# STEP 3

## Validation Engine

Engine

```
validation_engine.py
```

Check

```
Missing Values

Wrong Boolean

Wrong Currency

Wrong Weight

Wrong Price

Wrong Image

Wrong Barcode

Wrong Inventory

Wrong Status
```

---

Output

```
Validation List
```

---

# STEP 4

## Duplicate Engine

Engine

```
duplicate_engine.py
```

Compare

```
Handle

SKU

Title

Vendor

Price

Barcode

Image

Variant

Weight

Type
```

Calculate

```
Confidence Score
```

Output

```
Duplicate

Possible Duplicate

Different Product
```

---

# STEP 5

## SKU Engine

```
sku_service.py
```

If

```
Same SKU

Different Product
```

↓

Generate

```
SKU001_DUP01
```

---

# STEP 6

## Transformation Engine

Responsible

```
transformation_engine.py
```

Do

```
Rename Column

Generate Missing Column

Normalize Boolean

Normalize Weight

Normalize Currency

Trim Spaces

Remove Empty Rows
```

---

# STEP 7

## QA Engine

Responsible

```
qa_engine.py
```

Generate

```
Header Report

Validation Report

Duplicate Report

Transformation Report
```

---

# STEP 8

## Export Engine

Responsible

```
export_engine.py
```

Generate

```
Shopify Ready CSV
```

---

# Database

Main PostgreSQL use karunga.

Tables

```
Jobs

Uploaded Files

Header Mapping

Validation Issues

Transformation Logs

QA Reports
```

---

# Job Flow

Har upload ka

```
JobID
```

banega.

Example

```
JOB001
```

Uske andar

```
Shopify.csv

Supplier.csv

QA

CSV

Logs
```

Sab save honge.

---

# API Structure

## Upload

```
POST

/api/upload/template
```

```
POST

/api/upload/supplier
```

---

## Compare

```
POST

/api/compare/header
```

---

## Validation

```
POST

/api/validate
```

---

## Duplicate

```
POST

/api/duplicate
```

---

## Transform

```
POST

/api/transform
```

---

## QA

```
GET

/api/report/{jobId}
```

---

## Download

```
GET

/api/export/{jobId}
```

---

# Frontend Flow

```
Dashboard

↓

Upload

↓

Header Compare

↓

Validation

↓

Transformation

↓

QA Report

↓

Download
```

---

# Technologies

```
FastAPI

Pandas

OpenPyXL

RapidFuzz

PostgreSQL

SQLAlchemy

Pydantic

Uvicorn
```

---

# Estimated Number of Backend Files

| Module       | Approx. Files |
| ------------ | ------------: |
| API          |             7 |
| Services     |             8 |
| Engines      |             7 |
| Models       |             6 |
| Schemas      |             5 |
| Utils        |             7 |
| Core         |             5 |
| Config/Entry |             3 |

**Total:** ~48–55 Python files (excluding tests and migrations).

---

# 🚀 Development Roadmap (Recommended)

Is project ko ek saath mat banao. Ye order follow karo:

### Phase 1 – Foundation

* FastAPI setup
* Folder structure
* PostgreSQL + SQLAlchemy
* File upload API
* Read CSV/Excel with Pandas

### Phase 2 – Header Comparison

* Read Shopify template headers
* Read supplier headers
* Exact matching
* Rename rules
* Missing/Extra field detection
* Header comparison response

### Phase 3 – Validation Engine

* Required field validation
* Data type validation
* Boolean, price, weight normalization
* Image URL validation
* Validation report

### Phase 4 – Duplicate Engine

* Configurable duplicate rules
* Confidence scoring
* Duplicate SKU detection
* Auto SKU generation for conflicts

### Phase 5 – Transformation

* Apply header renames
* Add missing columns
* Normalize values
* Generate final DataFrame

### Phase 6 – QA & Export

* QA summary
* Transformation log
* Shopify-ready CSV generation
* Download API

### Phase 7 – AI Features (Later)

* AI/NLP header matching
* Semantic duplicate detection
* Learning from previous mappings

**Meri advice:** AI ko **last phase** mein rakho. Pehle pura rule-based engine stable banao. Jab deterministic pipeline 100% reliable ho jaye, tab AI sirf unknown headers aur ambiguous matches resolve kare. Isse project production-ready bhi rahega aur maintain bhi aasaan hoga.
