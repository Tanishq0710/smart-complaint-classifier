# Smart Complaint Classification & Management System

> **Subject:** Natural Language Processing with Large Models  
> **Institute:** MIT School of Computing, Pune — Department of Computer Science & Engineering  
> **Type:** Edge AI Project · Python · Streamlit · SQLite · scikit-learn · Raspberry Pi 5

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Tech Stack](#2-tech-stack)
3. [File Structure](#3-file-structure)
4. [NLP Concepts Used (Syllabus Mapping)](#4-nlp-concepts-used-syllabus-mapping)
5. [System Architecture](#5-system-architecture)
6. [Database Schema](#6-database-schema)
7. [Complaint Workflow](#7-complaint-workflow)
8. [Model Performance](#8-model-performance)
9. [Setup — Windows](#9-setup--windows)
10. [Setup — Raspberry Pi 5](#10-setup--raspberry-pi-5)
11. [Wi-Fi Network Access](#11-wi-fi-network-access)
12. [Staff Login](#12-staff-login)
13. [Limitations & Future Work](#13-limitations--future-work)

---

## 1. Project Overview

The **Smart Complaint Classification and Management System** is an end-to-end, locally hosted complaint management platform built on **Edge AI** principles.

| Component | Description |
|-----------|-------------|
| 📊 **Flask Demo** (`app.py`) | Original NLP classifier dashboard — unchanged |
| 📱 **Customer Portal** (`customer_app.py`) | Submit complaints + track status by ID |
| 🛡️ **Staff Dashboard** (`staff_app.py`) | Login, manage, respond to complaints |
| 🗄️ **SQLite Database** (`complaints.db`) | Local persistent storage, no cloud |
| 🤖 **NLP Classifier** (`complaint_classifier.joblib`) | TF-IDF + Logistic Regression, 6 categories |
| 💡 **Urgency Hints** (`sentiment.py`) | VADER sentiment → Low/Medium/High suggestion |

**6 Complaint Categories:** `Technical` · `Billing` · `Delivery` · `Service` · `Account` · `Other`

---

## 2. Tech Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Language | Python | 3.11 | Core runtime |
| ML / NLP | scikit-learn | 1.9.1 | TF-IDF + Logistic Regression |
| Sentiment | vaderSentiment | 3.3.2 | Urgency detection |
| Model I/O | joblib | 1.6.0 | Load `.joblib` model file |
| Data | pandas / numpy | 3.0.6 / 2.4.6 | Dataset handling |
| Web (Demo) | Flask | 3.1.3 | Original NLP dashboard `:5000` |
| Web (UI) | Streamlit | 1.67.0 | Customer `:8501` + Staff `:8503` |
| Database | SQLite | Built-in | Local complaint storage |
| Hardware | Raspberry Pi 5 | — | Edge deployment |

---

## 3. File Structure

```
smart-complaint-classifier/
├── app.py                              ← Flask NLP demo (UNCHANGED)
├── complaint_classifier.joblib         ← Trained model (UNCHANGED)
├── complaint_classification_dataset_v2.csv
├── templates/index.html                ← Flask HTML (UNCHANGED)
├── static/style.css                    ← Dashboard CSS (UNCHANGED)
├── requirements.txt                    ← Original dependencies
│
└── complaint_mgmt/                     ← Full extension lives here
    ├── database.py                     ← SQLite schema + CRUD
    ├── classifier.py                   ← Wraps existing .joblib model
    ├── sentiment.py                    ← VADER urgency analysis
    ├── auth.py                         ← Salted-SHA256 password auth
    ├── customer_app.py                 ← Streamlit Customer Portal :8501
    ├── staff_app.py                    ← Streamlit Staff Dashboard :8503
    ├── requirements_ext.txt            ← Extra deps (streamlit, vader)
    ├── start_customer.bat              ← Windows launcher (customer)
    ├── start_staff.bat                 ← Windows launcher (staff)
    ├── run_pi.sh                       ← Raspberry Pi launcher
    ├── generate_report.py              ← PDF report generator
    └── complaints.db                   ← SQLite DB (auto-created on first run)
```

---

## 4. NLP Concepts Used (Syllabus Mapping)

### Unit I — Word Level Analysis
| Concept | Status | How Used |
|---------|--------|----------|
| Tokenization | ✅ Used | `TfidfVectorizer` tokenises complaint text into word tokens |
| Bag of Words | ✅ Used | TF-IDF is a weighted extension of the BoW model |
| **TF-IDF** | ✅ Core Feature | Primary feature extraction for all classification |
| Normalization | ✅ Used | TfidfVectorizer applies L2 normalisation by default |
| N-gram Model | ✅ Used | `ngram_range=(1,2)` captures unigrams + bigrams |
| Corpora | ✅ Used | `complaint_classification_dataset_v2.csv` is the domain corpus |
| Stemming / Lemmatization | ⚡ Related | Not explicitly applied; vocabulary covers word forms |
| Word2Vec / GloVe | ❌ Not Used | Dense embeddings are future scope |

### Unit II — Syntactic Analysis
| Concept | Status | How Used |
|---------|--------|----------|
| **TF-IDF** | ✅ Core | Directly from Unit II; core classification feature |
| **Information Extraction** | ✅ Used | Classification extracts category/intent from unstructured text |
| Stop Words | ✅ Used | `stop_words='english'` in TfidfVectorizer |
| POS Tagging | ⚡ Related | Background concept; VADER uses grammatical cues |
| HMM / CRF / CFG | ❌ Not Used | Sequence models not needed for document classification |
| Parsing | ❌ Not Used | Full syntactic parsing out of scope |

### Unit III — Semantic Analysis
| Concept | Status | How Used |
|---------|--------|----------|
| **Sentiment Analysis** | ✅ Used | VADER compound score → Low/Medium/High urgency hint |
| **Information Retrieval** | ✅ Used | Staff dashboard filters complaints by category + status |
| Lexical Semantics | ⚡ Related | Category vocabulary clusters (e.g. "invoice"→Billing) |
| WordNet / WSD | ❌ Not Used | VADER uses its own lexicon, not WordNet |

### Unit IV — Discourse & Pragmatic Analysis
| Concept | Status | How Used |
|---------|--------|----------|
| Context | ✅ Used | Full complaint context shown to staff (name, text, history, response) |
| Speech Acts | ⚡ Related | Complaints are speech acts (requests/complaints); VADER captures affect |
| Discourse Cohesion | ⚡ Related | Full complaint text processed as a coherent discourse unit |
| Dialogue Systems | ⚡ Related | Submit → classify → staff respond → customer track = simplified dialogue loop |

### Unit V — Contemporary NLP
| Concept | Status | Notes |
|---------|--------|-------|
| **Edge AI Deployment** | ✅ Implemented | Full stack on Raspberry Pi 5, local Wi-Fi, no internet |
| Attention / Transformers | ❌ Not Implemented | Intentionally excluded for edge/Pi suitability |
| BERT / GPT / T5 | ❌ Not Implemented | Requires GPU; future scope |
| Hugging Face | ❌ Not Implemented | Future: distilbert for classification |
| BiLSTM | ❌ Not Implemented | Not needed for document-level classification |
| NMT (MarianMT / IndicTrans) | ❌ Not Implemented | Future: multilingual complaint support |
| BLEU/ROUGE/BERTScore | ⚡ Related | Not used; classification uses Accuracy/F1/Precision/Recall |

> **Honest note:** Transformer attention, fine-tuning, and quantization are **not implemented**. The classifier is TF-IDF + Logistic Regression — lightweight, fast, and suitable for Raspberry Pi 5.

---

## 5. System Architecture

```
📱 Customer Phone  ──→  Streamlit :8501  ──→  classifier.py + sentiment.py
                                          ──→  database.py (complaints.db)

🖥️  Staff Laptop    ──→  Streamlit :8503  ──→  auth.py
                                          ──→  database.py (complaints.db)

📊 Demo Browser    ──→  Flask :5000      ──→  app.py (original, unchanged)

All components access:
    complaints.db  ←─  Single SQLite file, all data local
```

---

## 6. Database Schema

### `complaints` table
| Column | Type | Description |
|--------|------|-------------|
| `complaint_id` | TEXT (PK) | Unique ID, e.g. `CMP-A3F2BC` |
| `customer_name` | TEXT | Customer's full name |
| `contact` | TEXT | Phone or email |
| `complaint_text` | TEXT | Full complaint description |
| `category` | TEXT | Auto-classified (6 categories) |
| `status` | TEXT | Pending / In Progress / Resolved / Rejected / Need Info |
| `urgency_hint` | TEXT | Low / Medium / High (VADER-derived) |
| `sentiment_score` | REAL | VADER compound score (−1.0 to +1.0) |
| `latency_ms` | REAL | Model inference time (milliseconds) |
| `submitted_at` | TEXT | ISO timestamp |
| `updated_at` | TEXT | ISO timestamp of last update |
| `staff_response` | TEXT | Staff reply message |
| `staff_username` | TEXT | Username of updating staff member |

### `staff_users` table
| Column | Type | Description |
|--------|------|-------------|
| `username` | TEXT (PK) | Staff login username |
| `password_hash` | TEXT | Salted SHA-256 hash |
| `role` | TEXT | `admin` or `staff` |

---

## 7. Complaint Workflow

```
Customer submits → [TF-IDF classify] → [VADER urgency] → SQLite (Pending)
                                                              ↓
                                                    Staff logs in → sees complaint
                                                              ↓
                                                    Staff updates status + response
                                                              ↓
                                                    Customer checks status by ID
```

**Status transitions:**
```
Pending → In Progress → Resolved (terminal)
Pending → Need Info   → (customer resubmits)
Pending → Rejected    (terminal)
```

---

## 8. Model Performance

| Metric | Value | Notes |
|--------|-------|-------|
| Accuracy | ~100% | Held-out 20% test set, stratified |
| Weighted F1 | ~100% | Accounts for class balance |
| Precision | ~100% | Weighted average across 6 classes |
| Recall | ~100% | Weighted average across 6 classes |
| Inference latency | < 1 ms | Per prediction (Windows laptop) |
| Categories | 6 | Technical, Billing, Delivery, Service, Account, Other |

---

## 9. Setup — Windows

### Install extra dependencies (once)
```powershell
cd d:\smart-complaint-classifier
.\venv\Scripts\pip install -r complaint_mgmt\requirements_ext.txt
```

### Start Customer Portal (Terminal 1)
```powershell
cd d:\smart-complaint-classifier\complaint_mgmt
..\venv\Scripts\python.exe -m streamlit run customer_app.py --server.port 8501 --server.address 0.0.0.0
```

### Start Staff Dashboard (Terminal 2)
```powershell
cd d:\smart-complaint-classifier\complaint_mgmt
..\venv\Scripts\python.exe -m streamlit run staff_app.py --server.port 8503 --server.address 0.0.0.0
```

### Start Original Flask Dashboard (optional)
```powershell
cd d:\smart-complaint-classifier
.\venv\Scripts\python.exe app.py
```

| App | URL |
|-----|-----|
| 📱 Customer Portal | http://localhost:8501 |
| 🛡️ Staff Dashboard | http://localhost:8503 |
| 📊 Flask Demo | http://localhost:5000 |

---

## 10. Setup — Raspberry Pi 5

```bash
# 1. Copy project
scp -r smart-complaint-classifier pi@raspberrypi.local:/home/pi/

# 2. Create venv and install
cd /home/pi/smart-complaint-classifier
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r complaint_mgmt/requirements_ext.txt

# 3. Run
bash complaint_mgmt/run_pi.sh

# 4. Find Pi IP
hostname -I
```

---

## 11. Wi-Fi Network Access

> All devices must be on the **same Wi-Fi** (or same hotspot). No internet needed.

**Find your server IP:**
```powershell
# Windows
ipconfig
# Look for "IPv4 Address" under Wi-Fi adapter → e.g. 192.168.1.42
```

```bash
# Raspberry Pi
hostname -I
```

**Share these links:**

| Who | URL |
|-----|-----|
| 📱 Customers (phone browser) | `http://192.168.1.42:8501` |
| 🖥️ Staff (laptop browser) | `http://192.168.1.42:8503` |

**Open Windows Firewall ports (run as Admin):**
```powershell
netsh advfirewall firewall add rule name="Complaint 8501" dir=in action=allow protocol=TCP localport=8501
netsh advfirewall firewall add rule name="Complaint 8503" dir=in action=allow protocol=TCP localport=8503
```

---

## 12. Staff Login

| Username | Password | Role |
|----------|----------|------|
| `admin` | `admin123` | admin |

**Add a new staff user:**
```python
# Run once from complaint_mgmt/ with venv active
from database import init_db, add_staff_user
init_db()
add_staff_user("staffname", "strongpassword", role="staff")
```

---

## 13. Limitations & Future Work

| Current Limitation | Future Enhancement |
|-------------------|-------------------|
| TF-IDF misses semantic context | Use `sentence-transformers` (all-MiniLM) |
| SHA-256 password hashing | Migrate to bcrypt / Argon2 |
| No HTTPS | Add nginx reverse proxy with TLS |
| No customer re-submission for Need Info | Link follow-up to original Complaint ID |
| No notifications | Integrate SMTP / Twilio for status alerts |
| English only | Add IndicTrans for regional languages |
| No transformer models | Fine-tune DistilBERT when GPU available |

---

## Security Notes

- Customers access **only their own complaint** via unique Complaint ID
- Staff passwords stored as **salted SHA-256 hashes** (never plaintext)
- All data stored **locally** — zero cloud transmission
- For production: add HTTPS, use bcrypt, enable Pi firewall (`ufw`)

---

*Smart Complaint Classification & Management System · MIT School of Computing, Pune · NLP with Large Models*
