from database.models import ClinicalSummary

def latest(db,sid): return db.query(ClinicalSummary).filter_by(history_session_id=sid).order_by(ClinicalSummary.version.desc()).first()
