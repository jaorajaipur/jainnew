# Paste this into PythonAnywhere WSGI editor
# Change YOUR_USERNAME to your PythonAnywhere username
import sys, os

path = '/home/YOUR_USERNAME'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ['SUPABASE_URL']         = 'https://fcrzvouxrvuvfdtnlgoe.supabase.co'
os.environ['SUPABASE_SERVICE_KEY'] = 'YOUR_SERVICE_KEY'
os.environ['AI_PROVIDER']          = 'openrouter'
os.environ['OPENROUTER_API_KEY']   = 'YOUR_OPENROUTER_KEY'
os.environ['AI_MODEL']             = 'openrouter/auto'
os.environ['SMTP_HOST']            = 'smtp.gmail.com'
os.environ['SMTP_PORT']            = '587'
os.environ['SMTP_USER']            = 'YOUR_EMAIL@gmail.com'
os.environ['SMTP_PASS']            = 'YOUR_GMAIL_APP_PASSWORD'
os.environ['IMAP_HOST']            = 'imap.gmail.com'
os.environ['IMAP_PORT']            = '993'

from jain_engine_v3 import app as application
