import sys
sys.path.insert(0, '.')

from auth import hash_password, verify_password
h = hash_password('admin123')
assert verify_password('admin123', h), 'auth fail'
print('auth.py         OK')

import database as db
db.init_db()
print('database.py     OK -- DB initialised')

import classifier as clf
r = clf.classify('My internet has been down for 3 days')
print('classifier.py   OK -- category:', r['category'], '| latency:', r['latency_ms'], 'ms')

import sentiment as snt
s = snt.analyse('I am extremely frustrated and angry!')
print('sentiment.py    OK -- urgency:', s['urgency_hint'], '| compound:', s['compound'])

cid = db.create_complaint(
    'Test User', 'test@test.com', 'Internet not working',
    'Technical', 'High', -0.7, r['latency_ms']
)
print('DB create       OK --', cid)

row = db.get_complaint(cid)
print('DB get          OK -- status:', row['status'])

db.update_complaint_status(cid, 'Resolved', 'Issue fixed', 'admin')
row2 = db.get_complaint(cid)
print('DB update       OK -- status:', row2['status'])

counts = db.count_by_category()
print('DB count        OK --', counts)

print()
print('All modules passed.')
