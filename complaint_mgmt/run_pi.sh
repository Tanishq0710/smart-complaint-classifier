#!/usr/bin/env bash
# run_pi.sh — Start both Streamlit apps on Raspberry Pi 5
# Run from the smart-complaint-classifier/ directory:
#   bash complaint_mgmt/run_pi.sh

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
VENV="$PROJECT_DIR/venv"

echo ""
echo "============================================="
echo " Smart Complaint Management System (Pi)"
echo "============================================="
echo ""

# Activate virtualenv
source "$VENV/bin/activate"

# Get local IP for sharing with phones
LOCAL_IP=$(hostname -I | awk '{print $1}')

echo "Local IP: $LOCAL_IP"
echo "Customer Portal : http://$LOCAL_IP:8501"
echo "Staff Dashboard : http://$LOCAL_IP:8502"
echo ""
echo "Connect all phones to the same Wi-Fi / hotspot."
echo "Press CTRL+C to stop both servers."
echo ""

# Start customer app in background
streamlit run "$SCRIPT_DIR/customer_app.py" \
    --server.port 8501 \
    --server.address 0.0.0.0 \
    --server.headless true &
CUSTOMER_PID=$!

# Start staff app in background
streamlit run "$SCRIPT_DIR/staff_app.py" \
    --server.port 8502 \
    --server.address 0.0.0.0 \
    --server.headless true &
STAFF_PID=$!

# Wait and clean up on exit
trap "kill $CUSTOMER_PID $STAFF_PID 2>/dev/null; echo 'Servers stopped.'" EXIT
wait
