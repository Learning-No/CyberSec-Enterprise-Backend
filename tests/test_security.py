from uuid import uuid4
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password

def test_password_hash_verifies_only_matching_password():
    stored = hash_password("correct horse battery staple")
    assert stored != "correct horse battery staple"
    assert verify_password("correct horse battery staple", stored)
    assert not verify_password("incorrect password", stored)

def test_access_token_round_trip():
    user_id = uuid4()
    token = create_access_token(user_id)
    assert decode_access_token(token) == user_id
