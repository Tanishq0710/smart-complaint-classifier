# Smart Complaint Management System — Extension

> Extends the existing Edge-Based Smart Complaint Classifier with a full complaint management workflow using **Streamlit + SQLite**, running 100% locally on Windows or Raspberry Pi 5.

---

## What's New (Extension)

| Feature | Detail |
|---|---|
| Customer portal | Submit complaints, check status by ID |
| Auto-classification | Existing TF-IDF + LR model (unchanged) |
| NLP urgency hints | VADER sentiment — displayed as suggestion only |
| Staff dashboard | Login, 6 KPI cards, full complaint table |
| Complaint management | Approve / Reject / In Progress / Need Info + response |
| Data storage | SQLite (`complaints.db`) — no cloud, fully offline |
| Raspberry Pi ready | Runs on Pi 5 via local Wi-Fi hotspot |

---

## Folder Structure

```
smart-complaint-classifier/
├── app.py                      ← Original Flask demo (unchanged)
├── complaint_classifier.joblib ← Original model (unchanged)
└── complaint_mgmt/
    ├── database.py             ← SQLite CRUD
    ├── classifier.py           ← Wraps existing model
    ├── sentiment.py            ← VADER urgency hints
    ├── auth.py                 ← Staff password hashing
    ├── customer_app.py         ← Streamlit port 8501
    ├── staff_app.py            ← Streamlit port 8502
    ├── requirements_ext.txt    ← Extra pip deps
    ├── run_windows.bat         ← Windows launcher
    └── run_pi.sh               ← Raspberry Pi launcher
```

---

## Setup — Windows

### 1. Install extra dependencies
```powershell
cd d:\smart-complaint-classifier
.\venv\Scripts\pip install -r complaint_mgmt\requirements_ext.txt
```

### 2. Start both apps
```powershell
# Option A — batch file (opens two windows)
complaint_mgmt\run_windows.bat

# Option B — manually in two separate terminals
.\venv\Scripts\streamlit run complaint_mgmt\customer_app.py --server.port 8501
.\venv\Scripts\streamlit run complaint_mgmt\staff_app.py   --server.port 8502
```

### 3. Open in browser
| App | URL |
|-----|-----|
| Customer Portal | http://localhost:8501 |
| Staff Dashboard | http://localhost:8502 |

---

## Setup — Raspberry Pi 5

### 1. Copy the project to the Pi
```bash
# On your PC (from smart-complaint-classifier parent folder):
scp -r smart-complaint-classifier pi@raspberrypi.local:/home/pi/
```

### 2. Create venv and install on Pi
```bash
cd /home/pi/smart-complaint-classifier
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r complaint_mgmt/requirements_ext.txt
```

### 3. Run
```bash
bash complaint_mgmt/run_pi.sh
```

### 4. Connect phones
- Share Wi-Fi hotspot from Pi (or connect all devices to same router)
- Customers open: `http://<PI_IP>:8501`
- Staff open:     `http://<PI_IP>:8502`
- Find Pi's IP:   `hostname -I`

---

## Default Staff Login

| Username | Password |
|----------|----------|
| `admin`  | `admin123` |

> **Change the password** in production — see "Adding Staff Users" below.

---

## Adding Staff Users

```python
# Run once from complaint_mgmt/ folder with venv active:
from database import init_db, add_staff_user
init_db()
add_staff_user("staffname", "securepassword", role="staff")
```

---

## NLP Features (Honest Scope)

| Feature | Implemented | Notes |
|---------|-------------|-------|
| Complaint classification | ✅ | TF-IDF + Logistic Regression, 6 categories |
| Inference latency measurement | ✅ | Measured per request, stored in DB |
| Urgency / sentiment hints | ✅ | VADER compound score → Low/Medium/High badge |
| Transformer attention | ❌ | Not implemented |
| Fine-tuning / quantization | ❌ | Not implemented |

Urgency hints are displayed as **suggestions** to staff. No complaint is automatically escalated or rejected based on urgency.

---

## Monitoring CPU / RAM on Raspberry Pi

```bash
# In a separate terminal while apps are running:
htop

# Or log it every 5 seconds:
while true; do
  echo "$(date) | CPU: $(vcgencmd measure_temp) | RAM: $(free -m | awk '/Mem/{print $3"/"$2" MB"}')"
  sleep 5
done
```

---

## Security Notes

- Customers cannot see other customers' complaints (they only have their own Complaint ID)
- Staff login is required; sessions are managed by Streamlit's session_state
- Passwords are stored as salted SHA-256 hashes (no plaintext)
- For production use, consider HTTPS (nginx reverse proxy) and stronger password storage (bcrypt)
