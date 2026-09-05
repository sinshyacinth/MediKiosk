import re
def normalize_phone(value): return re.sub(r'\s+','',value) if value else value
def normalize_language(value): return (value or 'en').strip().lower()
