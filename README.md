# CivicShield AI
### *Safer Streets. Safer Digital Lives.*

An AI-Powered Urban Safety and Cybersecurity Awareness Web Platform developed as an MCA In-Sem Capstone Project at **Thakur Institute of Management Studies, Career Development & Research (TIMSCDR)**, Kandivali, Mumbai.

---

## Authors
* **Isha Dhruvabal Sawant**
* **Akanksha Shyamkumar Shah**

---

## About the Project

Public safety in everyday life spans two distinct environments: the **physical streets and neighborhoods** people travel through, and the **digital spaces** where they communicate, bank, shop, and work. Hazards in both areas affect citizens daily, yet they are almost always handled by disconnected systems—forcing people to use separate apps, separate accounts, and separate reporting channels without clear feedback or guidance.

**CivicShield AI** brings both sides of safety together under **one unified registration, one login, and one dashboard**, while keeping their data, workflows, and metrics strictly separate:

1. **Urban Safety Module:** Enables citizens to report local civic infrastructure issues—potholes, broken streetlights, illegal garbage dumping, and water leakage—with descriptions, addresses or GPS coordinates, and photographic evidence. Every report generates a unique tracking ID (`CS-YYYY-NNNN`), maintains a full status audit trail, appears on an interactive map, and routes to an administrative console for resolution management. An integrated **MobileNetV2** deep-learning image classifier analyzes uploaded photos and suggests a probable issue category for user confirmation.
2. **Digital Safety Module:** Equips users with an explainable, rule-based **Threat Analyzer** to inspect suspicious SMS messages, emails, and URLs for phishing and scam indicators—without ever opening external links or storing sensitive unredacted digits. Users can also evaluate their personal cyber hygiene through a weighted **Cybersecurity Risk Assessment** with tailored recommendations, study practical scam-awareness lessons, and test their knowledge via a server-graded quiz.

---

## Core Design Principles

* **Strict Separation of Risk Domains:** Physical civic issues and digital security habits are fundamentally different kinds of risk. CivicShield AI displays Urban Safety and Digital Safety panels side by side on the user dashboard and never merges them into a single combined score.
* **Human-in-the-Loop AI Assistance:** The image classifier only *suggests* a category (`AI suggests...`) with a one-click option to accept it; the citizen always confirms the final category before submission. Predictions below **60% confidence** explicitly report *"not sure"* rather than forcing an inaccurate guess.
* **Honest, Explainable Threat Guidance:** The Threat Analyzer never labels a message or link as completely *"safe"*—a `Low` risk result strictly means *"no obvious warning signs found."* Every analysis lists the exact red flags detected alongside actionable safety steps, including India's National Cyber Crime Reporting Portal (`cybercrime.gov.in`) and Helpline (`1930`).
* **Privacy & Data Minimization by Design:** Before storing any threat-check history, runs of 4 or more digits (such as phone numbers, card numbers, or OTPs) are masked as `####`, URL query strings are stripped, and only a 200-character excerpt is retained. Public analytics expose aggregated charts only, with zero personally identifiable information (PII).

---

## Key Features

### Urban Safety Module
* **Guided Civic Issue Reporting (`/report-issue`):** Submit complaints across five categories (`pothole`, `streetlight`, `garbage`, `water_leakage`, `other`) with validated descriptions (10–1,000 characters), address or GPS coordinates, and optional JPEG/PNG photo uploads (up to 5 MB, verified via real file-header magic bytes and stored under randomized filenames).
* **AI Image Category Suggestion (`/ai-analysis` & `/api/classify-image`):** Uses transfer learning on **MobileNetV2** (PyTorch) to classify infrastructure photos into the five civic categories, returning top-3 softmax probabilities and confidence thresholds.
* **Unique Reference IDs & Lifecycle Tracking (`/my-complaints`):** Automatically assigns sequential complaint numbers (`CS-YYYY-NNNN`) inside an atomic database transaction and logs every status transition (`submitted`, `under_review`, `in_progress`, `resolved`, `rejected`) with timestamps and administrator remarks.
* **Interactive Issues Map (`/issues-map` & `/api/map-issues`):** Displays geolocated complaints on an OpenStreetMap layer via **Leaflet.js**, with status-coded markers and privacy-safe popups rendered strictly via `textContent`.
* **Administrative Management Console (`/admin` & `/admin/complaint/<id>`):** Role-restricted dashboard for administrators to filter all complaints by status or category, review uploaded evidence, update resolution stages with remarks, and inspect registered users and contact inquiries.

### Digital Safety Module
* **Explainable Message & URL Threat Analyzer (`/threat-analyzer` & `/api/analyze`):** Evaluates pasted messages and up to 3 embedded URLs against weighted phishing heuristics:
  * *Message Indicators:* Urgent/panic language (`+15`), OTP/PIN/password requests (`+30`), fake prize/refund lures (`+15`), advance fee/money requests (`+20`), legal/arrest threats (`+20`), bank/government/KYC impersonation (`+10`), and malicious app/screen-share prompts (`+25`).
  * *URL Indicators:* Brand spoofing on unofficial domains (`+35`), raw IP addresses (`+30`), `@` symbol obfuscation (`+25`), punycode domains (`+25`), URL shorteners (`+15`), high-risk TLDs such as `.xyz` or `.top` (`+15`), missing HTTPS (`+10`), excessive subdomains or hyphens (`+10`), sensitive URL keywords (`+10`), and abnormal URL length (`+5`).
  * *Risk Classification:* Scores (capped at 100) map to **High** (`45+`), **Medium** (`20–44`), or **Low** (`<20`), paired with itemized explanations and next-step guidance.
* **Weighted Cybersecurity Risk Assessment (`/risk-assessment`):** A 10-question self-assessment scored across `Yes` (`2`), `Sometimes` (`1`), and `No` (`0`) responses multiplied by topic weights, categorizing cyber hygiene into **Good** (`75%+`), **Needs Improvement** (`40–74%`), or **At Risk** (`<40%`), highlighting the primary area of concern and prioritizing actionable fixes.
* **Cybersecurity Awareness Centre (`/awareness`):** Features 6 interactive scam-prevention lessons and an 8-question assessment quiz graded entirely on the server so answer keys are never exposed in client-side source code.

### Unified Experience & Platform Analytics
* **Dual-Panel User Dashboard (`/dashboard`):** Displays personal Urban Safety summaries (total complaints, resolved count, awaiting action, top categories, recent submissions) alongside Digital Safety summaries (assessments taken, best quiz score, threat checks run, latest risk posture) filtered strictly to the authenticated user.
* **Aggregated Platform Analytics (`/analytics`):** Visualizes system-wide trends using **Chart.js** across six interactive charts: complaints by category, complaints by status, monthly complaint volume, assessment score distribution, threat check risk levels, and most common cybersecurity concerns.

---

## Technology Stack

| Layer | Technologies Used |
| :--- | :--- |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript (ES6+), Jinja2 Templates, Leaflet.js (OpenStreetMap), Chart.js |
| **Backend** | Python 3.12, Flask (Blueprint Architecture), Werkzeug (`scrypt` password hashing), `python-dotenv` |
| **Database** | MySQL 8.0 (`mysql-connector-python` with parameterized queries & transactions) |
| **AI / Machine Learning** | PyTorch, torchvision (MobileNetV2 transfer learning), Pillow, NumPy |

---

## Architecture & Directory Structure

CivicShield AI is organized into modular Flask blueprints, dedicated service layers, and separated frontend assets across 15 core pages (plus an admin complaint detail view):

```text
civicshield-ai/
├── app.py                      # Application entry point, session config & blueprint registration
├── config.py                   # Environment variable & path configuration
├── db.py                       # MySQL database connection manager
├── utils.py                    # Auth decorators (@login_required, @admin_required) & validation helpers
├── train_model.py              # MobileNetV2 transfer-learning training & evaluation pipeline
├── requirements.txt           # Python package dependencies
├── .gitignore                 # Excludes .env, venv/, uploads/, dataset/, and .pt model weights
│
├── database/
│   ├── schema.sql             # 11 normalized MySQL tables with foreign keys & constraints
│   ├── seed.sql               # Seed data for weighted cybersecurity assessment questions
│   └── seed_awareness.sql     # Seed data for 6 awareness lessons and 8 quiz questions
│
├── models/
│   └── labels.json            # Index-to-category mapping for the 5 civic issue classes
│
├── routes/
│   ├── __init__.py
│   ├── main_routes.py         # Public routes: Home (/), About (/about), Contact (/contact)
│   ├── auth_routes.py         # Authentication: Register (/register), Login (/login), Logout
│   ├── dashboard_routes.py    # Unified User Dashboard (/dashboard)
│   ├── civic_routes.py        # Urban Safety pages & /api/classify-image, /api/map-issues
│   ├── cyber_routes.py        # Digital Safety pages & /api/analyze endpoint
│   ├── admin_routes.py        # Admin Console (/admin) & complaint resolution (/admin/complaint/<id>)
│   └── analytics_routes.py    # Aggregated Analytics Dashboard (/analytics)
│
├── services/
│   ├── image_classifier.py    # PyTorch MobileNetV2 inference wrapper & confidence handling
│   ├── threat_analyzer.py     # Rule-based message/URL phishing scorer & PII redactor
│   └── risk_scoring.py        # Weighted cybersecurity self-assessment scoring engine
│
├── static/
│   ├── css/                   # Modular stylesheets (main, auth, dashboard, civic, cyber, admin)
│   └── js/                    # Page controllers, Leaflet map, Chart.js & fetch API handlers
│
└── templates/                 # 16 Jinja2 HTML templates inheriting from base.html
