from app.services.ai_service import _FallbackState,_fallback_flags

def test_fallback_extracts_vitals_and_red_flags():
    s=_FallbackState('en'); r=s.process_answer('I have chest pain and fever for 2 days, weight 70 kg, height 175 cm, temperature 101 F','en')
    assert r['clinical_data']['vitals']['weight_kg']==70.0
    assert r['clinical_data']['vitals']['height_cm']==175.0
    assert r['clinical_data']['vitals']['temperature_c'] > 37
    assert _fallback_flags(r['clinical_data'])
