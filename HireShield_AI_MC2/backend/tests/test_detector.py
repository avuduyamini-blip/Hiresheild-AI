from services.detector import analyze_offer

def test_registration_fee_flag():
    result = analyze_offer("Pay a registration fee immediately. Contact recruiter@gmail.com")
    assert result["risk_score"] > 0
    assert any(x["type"] == "registration_fee" for x in result["red_flags"])

def test_empty_flags_can_be_genuine():
    result = analyze_offer("Apply through the official company careers website. No application fee.")
    assert result["verdict"] == "genuine"
