import os
from pathlib import Path
from .db import ROOT

def load_env():
    p = ROOT / '.env'
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip() and (not line.lstrip().startswith('#')) and ('=' in line):
                k, v = line.split('=', 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

def config():
    load_env()
    production = os.getenv('APP_ENV') == 'production'
    db = os.getenv('DATABASE_URL', str(ROOT / 'clubevents.db'))
    base = os.getenv('BASE_URL', 'http://localhost:3000').rstrip('/')
    if production and (not db.startswith(('postgresql://', 'postgres://')) or not base.startswith('https://') or (not os.getenv('GOOGLE_CLIENT_ID')) or (not os.getenv('GOOGLE_CLIENT_SECRET'))):
        raise RuntimeError('Production requires PostgreSQL, HTTPS BASE_URL and Google credentials')
    return {'db': db, 'base': base, 'production': production, 'port': int(os.getenv('PORT', '3000')), 'google_id': os.getenv('GOOGLE_CLIENT_ID', ''), 'google_secret': os.getenv('GOOGLE_CLIENT_SECRET', '')}
