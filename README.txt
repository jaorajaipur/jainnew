Jain Contacts Campaign System v3
==================================
Matches actual Supabase schema: public.jain_contacts (bigserial id)

COLUMNS IN YOUR TABLE:
  id, name, mobile, email, email_contact, address,
  city, pincode, state, company, salary,
  work_experience, level, created_at

SETUP ORDER:
1. Run jain_campaigns_schema_v3.sql in Supabase SQL Editor
   (creates jain_campaigns and jain_messages tables)

2. Import contacts:
   pip install supabase python-dotenv
   python import_jain_v2.py --file merged_deduped.csv --limit 500

3. Run engine locally:
   pip install -r requirements.txt
   python jain_engine_v3.py
   Test: http://localhost:5001/health

4. Open HTML files in Chrome:
   jain_search.html        Search 164,873 contacts
   jain_campaign_v2.html   Launch campaigns (enter http://localhost:5001)
   jain_dashboard_v2.html  Monitor campaigns

DEPLOY TO PYTHONANYWHERE (free, always-on):
1. Upload jain_engine_v3.py + requirements.txt to PythonAnywhere
2. Bash: mkvirtualenv --python=/usr/bin/python3.11 jain-venv
3. Bash: pip install -r requirements.txt
4. Web tab -> Manual config -> Python 3.11
5. Paste wsgi_pythonanywhere.py into WSGI editor (edit credentials)
6. Reload -> test: https://USERNAME.pythonanywhere.com/health

SEGMENTS AVAILABLE (v3 - based on actual columns):
  email_ready   - email not null
  whatsapp      - mobile not null
  both          - email + mobile both present
  professionals - company + email not null
  senior        - level contains Manager/Director/VP
  with_salary   - salary not null
  experienced   - work_experience not null
  maharashtra   - state contains MAHARASHTRA
  delhi         - state contains DELHI
  rajasthan     - state contains RAJASTHAN
  gujarat       - state contains GUJARAT
  mp            - state contains MADHYA
  all_contacts  - everyone
