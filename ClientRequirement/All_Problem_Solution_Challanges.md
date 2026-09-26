Haan bhai. Ab main tumhare **actual client requirement** ko base bana ke pura project break karta hoon. Tumne jo SSC demo banaya hai, uska **login/session monitoring concept reusable hai**, lekin GeM project mein main focus **Tender monitoring + change detection + Google Sheet synchronization** hoga.

Maine current official GeM material bhi check kiya: GeM describes the platform as an end-to-end procurement system, and its current training material explicitly covers buyer/seller registration, procurement, and **Bid and RA Participation**. ([Gov e-Marketplace][1])

---

# 🏗️ GeM Tender Automation — Complete A–Z Plan

## 1. Actual Problem Kya Hai?

Client manually GeM par baar-baar check nahi karna chahta.

Current manual process:

```text
Employee
   ↓
Open GeM
   ↓
Login
   ↓
Search Tenders
   ↓
Read Tender
   ↓
Copy details
   ↓
Open Excel/Google Sheet
   ↓
Paste
   ↓
Next Tender
   ↓
Again after 5/10/15 minutes
   ↓
Repeat
```

### Client kya chahta hai?

```text
                 ┌──────────────┐
                 │   GeM Portal │
                 └──────┬───────┘
                        ↓
                 Fetch Tenders
                        ↓
              Extract Tender Data
                        ↓
                Validate / Clean
                        ↓
              Tender ID Detection
                 ↙            ↘
              NEW            EXISTING
               ↓                 ↓
            INSERT            COMPARE
                                 ↓
                              CHANGED?
                            ↙          ↘
                          YES           NO
                           ↓             ↓
                        UPDATE        IGNORE
                           ↓
                    Google Sheets
                           ↓
                    Logs + Alerts
```

---

# 2. Sabse Important — API vs Browser Automation

Requirement mein first line ye honi chahiye:

> **API first, browser automation second.**

Matlab directly Playwright banana start nahi karna.

Pehle feasibility:

```text
GeM
 ↓
Official API available?
 ↓
YES ─────────→ API Integration
 ↓
NO
 ↓
Authorized browser-accessible data?
 ↓
YES ─────────→ Playwright
 ↓
NO
 ↓
Project limitation / authorized alternative
```

Ye bahut important hai.

GeM ke official documentation mein portal ownership, monitoring, supervision aur website policies ka framework hai; isliye automation ko portal ke permitted access/policies ke according design karna hoga. ([Gov e-Marketplace][2])

---

# 3. Tumhara Existing Demo Kaam Aayega?

### YES — but only as foundation.

Tumne jo banaya:

```text
Playwright
 ↓
Login
 ↓
Persistent Session
 ↓
is_logged_in()
 ↓
Dashboard
 ↓
Extraction
 ↓
FastAPI
 ↓
JSON
 ↓
Excel
```

Isko discard nahi karna.

Isko convert karenge:

```text
GeM Automation
│
├── Authentication
│   ├── login
│   ├── session
│   └── session_check
│
├── Tender
│   ├── discovery
│   ├── extraction
│   ├── validation
│   └── normalization
│
├── Change Detection
│
├── Storage
│   ├── Database
│   ├── JSON
│   └── Excel
│
├── Google Sheets
│
├── Monitoring
│
├── Alerts
│
└── API
```

---

# 4. Main Difference: SSC Demo vs GeM Project

Tumhara SSC demo:

```text
Login
 ↓
Dashboard
 ↓
Profile
 ↓
JSON
 ↓
Excel
```

GeM:

```text
Login
 ↓
Tender Search
 ↓
Multiple Tenders
 ↓
Tender Details
 ↓
Extract
 ↓
Normalize
 ↓
Unique ID
 ↓
Compare
 ↓
Insert / Update
 ↓
Google Sheets
 ↓
Monitoring
```

**Yahi actual project ka core hai.**

---

# 5. Required Tender Data Model

Minimum fields:

```python
class Tender(BaseModel):

    tender_id: str

    tender_title: str | None

    tender_details: str | None

    closing_date: datetime | None

    tender_status: str | None
```

Lekin production mein main isse thoda bada rakhunga:

```text
tender_id
tender_title
tender_details
organisation
department
bid_start_date
closing_date
tender_status
tender_url
category
quantity
location
last_updated
scraped_at
source
```

Client ne minimum 5 fields diye hain, baaki future-proofing ke liye.

---

# 6. Tender ID Sabse Important Hai

Client requirement:

> Tender ID unique identifier hai.

Example:

```text
Bid No: GEM/2026/B/1234567
```

Database mein:

```text
tender_id = GEM/2026/B/1234567
```

### New tender

```text
GEM/2026/B/1234567
```

database mein nahi hai:

```text
INSERT
```

### Existing tender

Same ID:

```text
GEM/2026/B/1234567
```

mil gaya:

```text
COMPARE
```

---

# 7. Change Detection

Suppose first time:

```text
Tender ID: 123

Closing Date:
21 Aug 2026

Status:
Active
```

Later:

```text
Tender ID: 123

Closing Date:
25 Aug 2026

Status:
Active
```

Tender ID same hai.

System:

```text
Old
Closing = 21 Aug

New
Closing = 25 Aug

        ↓

CHANGE DETECTED
```

Then:

```text
UPDATE GOOGLE SHEET
```

Duplicate row nahi banegi.

---

# 8. Hash-Based Change Detection

Ye production mein useful rahega.

Fields:

```python
tracked_data = {
    "tender_title": tender.title,
    "tender_details": tender.details,
    "closing_date": tender.closing_date,
    "tender_status": tender.status
}
```

Hash:

```text
SHA256(tracked_data)
```

Example:

```text
OLD HASH
abc123

NEW HASH
abc999
```

Different:

```text
CHANGED
```

Same:

```text
NO CHANGE
```

Isse unnecessary Google Sheet updates kam honge.

---

# 9. Data Normalization

Website ka data clean nahi hota.

Example:

```text
"  Active "
```

should become:

```text
"Active"
```

Date:

```text
21/08/2026
```

normalize:

```text
2026-08-21
```

Title:

```text
"Supply  Of  Computers"
```

normalize:

```text
"Supply Of Computers"
```

---

# 10. Validation Layer

Extraction ke baad direct Google Sheet mein mat bhejna.

Wrong architecture:

```text
Website
 ↓
Google Sheet
```

Correct:

```text
Website
 ↓
Extraction
 ↓
Validation
 ↓
Normalization
 ↓
Deduplication
 ↓
Change Detection
 ↓
Google Sheet
```

Example:

```python
if not tender.tender_id:
    raise ValidationError("Tender ID missing")
```

---

# 11. Missing Data Problem

Suppose page:

```text
Tender ID       = available
Title           = available
Closing Date    = missing
Status          = available
```

System ko crash nahi karna chahiye.

Instead:

```text
closing_date = None
```

and log:

```text
WARNING:
Tender 123456 closing date missing
```

---

# 12. Google Sheet Architecture

Sheet:

| Tender ID | Title          | Details | Closing Date | Status | Updated |
| --------- | -------------- | ------- | ------------ | ------ | ------- |
| GEM001    | Laptop Supply  | ...     | 21-08-2026   | Active | 10:31   |
| GEM002    | Printer Supply | ...     | 22-08-2026   | Active | 10:32   |

Tender ID:

```text
UNIQUE KEY
```

---

# 13. Google Sheet Update Algorithm

Pseudo:

```python
existing_rows = get_sheet_data()

index = {
    row["tender_id"]: row_number
    for row in existing_rows
}
```

Then:

```python
for tender in new_tenders:

    if tender.id not in index:

        insert_row(tender)

    else:

        old = get_existing(tender.id)

        if has_changed(old, tender):

            update_row(tender)
```

Result:

```text
NEW
 ↓
INSERT

EXISTING + CHANGED
 ↓
UPDATE

EXISTING + SAME
 ↓
NOTHING
```

---

# 14. Database Kyu Chahiye?

Client ne Google Sheet bola hai.

Lekin **sirf Google Sheet ko database mat banao.**

Better:

```text
GeM
 ↓
Python
 ↓
PostgreSQL
 ↓
Google Sheets
```

Database:

```text
tenders
```

Fields:

```text
id
tender_id
title
details
closing_date
status
hash
source_url
created_at
updated_at
last_seen_at
```

### Why?

Google Sheet:

* reporting
* client viewing
* export

PostgreSQL:

* source of truth
* deduplication
* history
* change detection
* reliability

---

# 15. Change History

Production mein ek aur table:

```text
tender_changes
```

Example:

```text
Tender ID
123

Field:
closing_date

Old:
21 Aug

New:
25 Aug

Changed At:
10:45 AM
```

Ye audit/debugging ke liye excellent hai.

---

# 16. Monitoring Loop

Tumne SSC mein jo poocha tha:

> Monitoring Loop kya hai?

Yahi actual use case hai.

```python
while True:

    tenders = fetch_tenders()

    process_tenders(tenders)

    sleep(POLL_INTERVAL)
```

Example:

```text
10:00 → Fetch
10:01 → Fetch
10:02 → Fetch
10:03 → Fetch
...
```

Lekin blindly 10-second polling nahi karenge.

GeM ke permitted rate/access behavior ko respect karna hoga.

---

# 17. Under One Minute Requirement

Client:

> Detection ke baad Google Sheet mein < 1 minute.

Important distinction:

```text
Website publication
       ↓
??? discovery delay
       ↓
Automation detects
       ↓
Extract
       ↓
Validate
       ↓
Google API
       ↓
Sheet
```

Client ka <1 minute target **detection → sheet update** hai.

Agar GeM ne new tender public feed/API response mein abhi expose hi nahi kiya, to automation usse magically detect nahi kar sakti.

Isliye README mein clearly:

```text
Target latency:
< 60 sec from successful tender discovery
```

likhna better hai.

---

# 18. CAPTCHA / OTP Challenge

Ye sabse bada challenge ho sakta hai.

Possible:

```text
CAPTCHA
OTP
Session expiry
MFA
Anti-bot
Rate limiting
Cloud protection
```

### Wrong approach:

```text
OCR CAPTCHA
 ↓
Bypass
```

### Correct:

```text
Official API
OR
Authorized browser session
OR
Human verification when required
```

Client requirement bhi explicitly kehta hai security mechanism bypass nahi karna.

---

# 19. Session Management

Tumhara current:

```python
launch_persistent_context()
```

concept useful hai.

Production:

```text
Browser
 ↓
Persistent Profile
 ↓
Cookies
 ↓
Session
```

Monitor:

```python
is_logged_in()
```

If session valid:

```text
continue
```

If expired:

```text
re-authenticate
```

But re-login only where the portal's permitted authentication flow allows it.

---

# 20. Credentials

Never:

```python
USERNAME = "abc"
PASSWORD = "xyz"
```

Use:

```env
GEM_USERNAME=
GEM_PASSWORD=
GOOGLE_CREDENTIALS=
```

And:

```text
.env
```

in `.gitignore`.

Tumne jo `.gitignore` setup kiya hai, wahi principle yahan continue hoga.

---

# 21. Google Credentials

Never:

```text
service-account.json
```

GitHub mein commit mat karna.

Production options:

```text
Environment Secret
Secret Manager
Docker Secret
VPS protected file
```

---

# 22. Retry System

Network fail:

```text
Request
 ↓
FAIL
 ↓
Retry 1
 ↓
FAIL
 ↓
Retry 2
 ↓
FAIL
 ↓
Retry 3
 ↓
Alert
```

But retries only for transient failures—not authentication/security failures.

---

# 23. Exponential Backoff

Instead of:

```text
retry
retry
retry
```

use:

```text
2 sec
5 sec
15 sec
30 sec
```

This avoids hammering the portal.

---

# 24. Timeout Handling

Example:

```python
page.goto(
    url,
    timeout=30000
)
```

If timeout:

```text
log error
retry
```

Automation crash nahi hona chahiye.

---

# 25. Portal HTML Change

Suppose today:

```html
<div class="tender-title">
```

Tomorrow:

```html
<div class="bid-title">
```

Scraper breaks.

### Solution

Use multiple strategies:

```text
Primary selector
       ↓
Fallback selector
       ↓
Validation
       ↓
Alert
```

And test extraction:

```python
assert tender.tender_id
```

---

# 26. Selector Strategy

Avoid fragile:

```css
div:nth-child(4) > span:nth-child(2)
```

Prefer semantic/stable:

```text
label
text
data attributes
specific IDs
role
```

---

# 27. Tender Discovery Problem

This is actually one of the hardest parts.

You need to determine:

```text
Where are new tenders?
```

Possible:

```text
Search page
Listing page
Category page
Bid page
API endpoint
Pagination
Filters
```

Prototype phase must answer this before production architecture.

---

# 28. Pagination

Suppose:

```text
Page 1 → 20 tenders
Page 2 → 20
Page 3 → 20
```

Need:

```python
while has_next_page:
    extract()
    next_page()
```

But don't fetch thousands of historical tenders every minute.

Use:

```text
date filter
status filter
last-seen ID
pagination limit
```

where permitted.

---

# 29. Duplicate Detection

Possible duplicates:

```text
same Tender ID
different URL
same tender across pages
same tender after refresh
```

Database constraint:

```text
UNIQUE(tender_id)
```

This is stronger than Python-only checking.

---

# 30. Concurrency Problem

Suppose two workers simultaneously see:

```text
Tender 123
```

Both think:

```text
not found
```

Both insert.

Solution:

```text
Database UNIQUE constraint
+
upsert
```

---

# 31. Google Sheet Race Condition

Two processes:

```text
Worker A → update
Worker B → update
```

Could conflict.

Solution:

```text
Single synchronization worker
```

or controlled locking.

---

# 32. API Design

Tumhare current FastAPI ko expand karenge.

### Health

```http
GET /health
```

### Manual monitoring status

```http
GET /api/monitor/status
```

### Tender list

```http
GET /api/tenders
```

### Single tender

```http
GET /api/tenders/{tender_id}
```

### Manual sync

```http
POST /api/sync
```

### Latest changes

```http
GET /api/tenders/changes
```

But production monitoring itself should run as a background service—not depend on an HTTP request.

---

# 33. FastAPI ka Role

Important:

**FastAPI scraper nahi hai.**

Architecture:

```text
FastAPI
   │
   ├── Monitoring status
   ├── Tender APIs
   ├── Manual sync
   └── Health check

Worker
   │
   ├── GeM discovery
   ├── extraction
   ├── validation
   ├── change detection
   └── Google Sheets
```

---

# 34. Background Worker

Better:

```text
main API
+
worker
```

Example:

```text
FastAPI
   │
   │
PostgreSQL
   │
   │
Tender Monitor Worker
   │
   ↓
GeM
   │
   ↓
Google Sheets
```

Deployment mein dono separate processes ho sakte hain.

---

# 35. Scheduler

Simple prototype:

```python
while True:
    sync()
    time.sleep(60)
```

Production mein:

```text
APScheduler
Celery
RQ
systemd timer
```

But requirement ke liye initially simple worker enough hai.

---

# 36. Logging

Production log:

```text
2026-08-21 10:30:01 INFO  Monitor started
2026-08-21 10:30:05 INFO  25 tenders discovered
2026-08-21 10:30:07 INFO  2 new tenders
2026-08-21 10:30:08 INFO  1 tender changed
2026-08-21 10:30:09 INFO  Google Sheet updated
```

Error:

```text
ERROR GeM page timeout
ERROR Tender ID missing
ERROR Google API unavailable
```

---

# 37. Log Rotation

Don't allow:

```text
app.log
```

to become 20 GB.

Use:

```text
RotatingFileHandler
```

Example:

```text
logs/
├── app.log
├── app.log.1
├── app.log.2
```

---

# 38. Alert System

Critical failures:

```text
GeM inaccessible
Session expired
HTML changed
Extraction failed
Google API failed
Worker stopped
```

Alert:

```text
Email
OR
Slack
```

Example:

```text
🚨 GeM Automation Alert

Type:
Extraction Failure

Reason:
Tender ID selector not found

Time:
10:45 AM
```

---

# 39. Health Monitoring

System ko pata hona chahiye:

```text
Last successful sync:
10:45:23

Last tender discovered:
10:44:58

Last Google update:
10:45:02

Worker:
RUNNING
```

Then:

```http
GET /health
```

returns:

```json
{
  "status": "healthy",
  "worker": "running",
  "last_sync": "2026-08-21T10:45:23",
  "last_google_sync": "2026-08-21T10:45:02"
}
```

---

# 40. Deployment

Local:

```text
Windows
Playwright
Python
```

Production:

```text
Linux VPS
   ↓
Python
   ↓
Playwright
   ↓
Chromium
   ↓
PostgreSQL
   ↓
FastAPI
   ↓
Worker
```

---

# 41. Process Management

Client ke according:

```text
systemd
Supervisor
Docker
```

Main recommendation:

```text
Docker
```

or simple VPS:

```text
systemd
```

---

# 42. Docker Architecture

```text
docker-compose
│
├── api
│   └── FastAPI
│
├── worker
│   └── Playwright Monitor
│
└── postgres
    └── Database
```

Google Sheets external service rahega.

---

# 43. Database Architecture

```text
PostgreSQL
│
├── tenders
│
├── tender_changes
│
├── sync_runs
│
└── system_events
```

---

# 44. `tenders`

```text
id
tender_id UNIQUE
title
details
organisation
closing_date
status
url
content_hash
first_seen_at
last_seen_at
updated_at
```

---

# 45. `sync_runs`

Har monitoring cycle ka record:

```text
started_at
finished_at
tenders_found
new_count
changed_count
error_count
status
```

Ye 24-hour acceptance test mein bahut useful hoga.

---

# 46. Google Sheet vs Excel

Tumhare demo mein:

```text
JSON
+
Excel
```

Client requirement:

```text
Google Sheet
```

So final architecture:

```text
Database
   ↓
Google Sheet
```

Excel optional deliverable/report export ho sakta hai:

```text
GET /api/export/excel
```

---

# 47. Data Flow — Final

```text
                   GeM
                    │
                    ▼
             Discovery Layer
                    │
                    ▼
            Extraction Layer
                    │
                    ▼
          Validation / Normalize
                    │
                    ▼
            Tender ID Lookup
                    │
           ┌────────┴────────┐
           ▼                 ▼
         NEW             EXISTING
           │                 │
           ▼                 ▼
        INSERT          Compare Hash
                             │
                     ┌───────┴───────┐
                     ▼               ▼
                   Changed         Same
                     │               │
                     ▼               ▼
                  UPDATE           SKIP
                     │
                     └───────┬───────┘
                             ▼
                       PostgreSQL
                             │
                             ▼
                       Google Sheets
                             │
                             ▼
                       Logging
                             │
                             ▼
                         Alerts
```

---

# 48. A-Z Challenges

| # | Challenge          | Solution                                   |
| - | ------------------ | ------------------------------------------ |
| A | API availability   | Official API feasibility first             |
| B | Bot protection     | Don't bypass; permitted access only        |
| C | CAPTCHA            | Authorized/manual verification if required |
| D | Duplicate tenders  | Unique Tender ID                           |
| E | Extraction errors  | Validation + fallback selectors            |
| F | Field missing      | Nullable fields + warning                  |
| G | Google API failure | Retry + alert                              |
| H | HTML changes       | Selector monitoring                        |
| I | Internet failure   | Retry/backoff                              |
| J | Job crash          | systemd/Docker restart                     |
| K | Key/security       | ENV/secrets                                |
| L | Login session      | Persistent session + expiry detection      |
| M | Monitoring         | Background worker                          |
| N | New tender         | Tender ID detection                        |
| O | Old tender         | Don't duplicate                            |
| P | Pagination         | Controlled pagination                      |
| Q | Rate limits        | Rate-aware polling                         |
| R | Race conditions    | DB unique constraint                       |
| S | Sheet sync         | Upsert/update logic                        |
| T | Tender changes     | Hash comparison                            |
| U | Unexpected UI      | Robust selectors                           |
| V | VPS failure        | Restart/health checks                      |
| W | Wrong data         | Pydantic validation                        |
| X | Excel consistency  | Export from DB                             |
| Y | 24h stability      | sync_runs + monitoring                     |
| Z | Maintenance        | README + modular architecture              |

---

# 49. Sabse Bade 5 Technical Risks

Priority wise:

### 🔴 #1 — GeM access/API feasibility

Sabse pehle solve.

### 🔴 #2 — CAPTCHA / OTP / anti-bot

Bypass plan nahi banana.

### 🔴 #3 — Tender discovery

Exactly kaunsi listing/API/feed reliable hai.

### 🔴 #4 — Change detection

Same Tender ID ke changed fields correctly identify karna.

### 🔴 #5 — <1 minute detection-to-sheet latency

Polling + Google API + extraction ko optimize karna.

---

# 50. Development Sequence — Tumhe Isi Order Mein Banana Hai

Tumhare requirement document mein jo sequence hai, main usko practical implementation mein aise divide karunga:

## Phase 1 — Feasibility

```text
GeM access
 ↓
API check
 ↓
Tender listing identify
 ↓
One tender open
 ↓
Required fields locate
```

**Output:** feasibility report.

---

## Phase 2 — Extraction Prototype

Sirf:

```text
1 Tender
 ↓
Tender ID
Title
Details
Closing Date
Status
 ↓
Python dictionary
```

Example:

```json
{
  "tender_id": "GEM/2026/B/1234567",
  "title": "Supply of Computers",
  "details": "...",
  "closing_date": "2026-08-25",
  "status": "Active"
}
```

---

## Phase 3 — Database

```text
PostgreSQL
 ↓
tenders
```

Then:

```text
INSERT
UPDATE
UPSERT
```

---

## Phase 4 — Change Detection

```text
Tender ID
 ↓
Existing?
 ↓
Hash compare
 ↓
Changed?
 ↓
UPDATE
```

---

## Phase 5 — Google Sheets

```text
DB
 ↓
Google Sheets
```

---

## Phase 6 — Monitoring

```text
Worker
 ↓
Every permitted interval
 ↓
Discover
 ↓
Process
 ↓
Sync
```

---

## Phase 7 — Authentication

Tumhare SSC demo ka concept yahan reuse:

```text
Session
 ↓
is_logged_in()
 ↓
Valid?
 ├── YES → continue
 └── NO → authorized re-auth flow
```

---

## Phase 8 — Error Handling

```text
Retry
Timeout
Logging
Alerts
```

---

## Phase 9 — Deployment

```text
Docker/VPS
 ↓
systemd
 ↓
24/7 worker
```

---

## Phase 10 — Acceptance Test

```text
24 Hours
 ↓
No crash
 ↓
No duplicates
 ↓
New tender detected
 ↓
Changed tender updated
 ↓
Google Sheet correct
 ↓
Logs available
```

---

# 51. Tumhara Current Project Structure

Ab tumhare current demo ko gradually production structure mein convert karna chahiye:

```text
gem-automation/
│
├── app/
│   ├── main.py
│   │
│   ├── api/
│   │   ├── routes/
│   │   │   ├── health.py
│   │   │   ├── tenders.py
│   │   │   └── monitoring.py
│   │   │
│   │   └── schemas/
│   │       └── tender.py
│   │
│   ├── automation/
│   │   ├── browser.py
│   │   ├── auth.py
│   │   ├── discovery.py
│   │   └── extractor.py
│   │
│   ├── services/
│   │   ├── tender_service.py
│   │   ├── change_detector.py
│   │   ├── google_sheets.py
│   │   └── alert_service.py
│   │
│   ├── database/
│   │   ├── models.py
│   │   ├── session.py
│   │   └── repositories.py
│   │
│   └── worker/
│       └── monitor.py
│
├── tests/
│   ├── test_extractor.py
│   ├── test_change_detector.py
│   └── test_validation.py
│
├── data/
│   └── exports/
│
├── logs/
│
├── config/
│   └── .env.example
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .gitignore
```

---

# 52. Ek Important Change

Tumhare current project mein:

```text
main.py
 ↓
Playwright
 ↓
Login
```

sab ek jagah hai.

Production mein **ye mat karna**.

Separate:

```text
API
≠
Automation
≠
Database
≠
Google Sheets
≠
Worker
```

Ye separation maintainability ke liye important hai.

---

# 53. Final Production Architecture

```text
                         ┌──────────────────────┐
                         │      GeM Portal      │
                         └──────────┬───────────┘
                                    │
                             API / Browser
                                    │
                                    ▼
                    ┌───────────────────────────┐
                    │    Tender Monitor Worker  │
                    │                           │
                    │ Discovery                 │
                    │ Extraction                │
                    │ Validation                │
                    │ Normalization             │
                    │ Change Detection          │
                    └─────────────┬─────────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │   PostgreSQL    │
                         │                 │
                         │ Tender Data     │
                         │ Changes         │
                         │ Sync History    │
                         └────────┬────────┘
                                  │
                       ┌──────────┴──────────┐
                       ▼                     ▼
              ┌────────────────┐    ┌────────────────┐
              │ Google Sheets  │    │ FastAPI        │
              │                │    │                │
              │ Client Output  │    │ REST API       │
              └────────────────┘    └───────┬────────┘
                                            │
                                            ▼
                                      Monitoring UI
                                            │
                                            ▼
                                     Logs / Alerts
```

---

## 🔥 Bottom line

Tumhara **SSC demo waste nahi gaya**. Actually usme tumne GeM project ke important building blocks already bana liye:

```text
Playwright
        ✅
Persistent Session
        ✅
Login Detection
        ✅
Dashboard Navigation
        ✅
Data Extraction
        ✅
FastAPI
        ✅
JSON
        ✅
Excel
        ✅
```

Ab GeM project mein next level add karna hai:

```text
                CURRENT DEMO
                     │
                     ▼
              GeM Feasibility
                     │
                     ▼
             Tender Extraction
                     │
                     ▼
             Pydantic Validation
                     │
                     ▼
             PostgreSQL Storage
                     │
                     ▼
            Tender ID Deduplication
                     │
                     ▼
             Change Detection
                     │
                     ▼
             Google Sheets API
                     │
                     ▼
             Continuous Monitor
                     │
                     ▼
             Logging + Alerts
                     │
                     ▼
                VPS + Docker
                     │
                     ▼
                24/7 SYSTEM
```

**Sabse pehla coding step abhi Google Sheet ya monitoring loop nahi hai.** Pehla step **GeM Feasibility Prototype** hai: *ek authorized/accessible tender ko identify karke exactly 5 required fields reliably extract karna*. Uske successful hone ke baad hi database, deduplication aur Google Sheets build karna chahiye. Isse client ke biggest risk—GeM access, data availability aur page structure—starting mein hi prove ho jayega.

[1]: https://assets-bg.gem.gov.in/resources/pdf/GeM_handbook.pdf?utm_source=chatgpt.com "G O V E R N M E N T"
[2]: https://assets-bg.gem.gov.in/resources/pdf/GTC_on_GeM_3.0_v1.14.pdf?utm_source=chatgpt.com "General terms and conditions on GeM 3.0 (Version 1.14)"
