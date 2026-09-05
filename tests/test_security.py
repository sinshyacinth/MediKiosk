from app.core.security import create_access_token, decode_access_token, hash_password, verify_password


def test_password_and_jwt_round_trip():
    password = "StrongPassword123!"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)

    token = create_access_token("12345678-1234-1234-1234-123456789012", "patient")
    payload = decode_access_token(token)
    assert payload["sub"] == "12345678-1234-1234-1234-123456789012"
    assert payload["role"] == "patient"
