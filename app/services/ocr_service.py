from datetime import datetime, timezone
from database.models import Document, OCRResult, ClinicalHistory
from app.integrations.ocr.engine import extract_text

def process_document(db,doc):
    try:
        text,method,pages=extract_text(doc.storage_path)
        doc.status='OCR_COMPLETED'; doc.page_count=pages; doc.ocr_completed_at=datetime.now(timezone.utc); doc.error_message=None
        r=OCRResult(document_id=doc.document_id,raw_ocr_text=text or '',language='en',page_count=pages,ocr_status='success',error_message=None); db.add(r)
        h=db.query(ClinicalHistory).filter_by(history_session_id=doc.history_session_id).first()
        if not h: h=ClinicalHistory(history_session_id=doc.history_session_id,clinical_data={}); db.add(h)
        d=dict(h.clinical_data or {}); oi=dict(d.get('ocr_information') or {}); docs=list(oi.get('documents_processed') or []); docs.append(str(doc.document_id)); oi['documents_processed']=list(dict.fromkeys(docs)); oi['extracted_text']=((oi.get('extracted_text') or '')+'\n'+(text or '')).strip(); oi['method']=method; d['ocr_information']=oi; h.clinical_data=d
        db.commit(); db.refresh(doc); return text
    except Exception as exc:
        doc.status='OCR_FAILED'; doc.error_message=str(exc); db.add(OCRResult(document_id=doc.document_id,raw_ocr_text='',language='en',page_count=None,ocr_status='error',error_message=str(exc))); db.commit(); raise
