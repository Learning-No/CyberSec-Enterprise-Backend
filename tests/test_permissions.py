import asyncio
import pytest
from fastapi import HTTPException
from app.api.deps import require_roles
from app.models.user import User

def test_admin_role_is_allowed():
    checker = require_roles("admin")
    user = User(role="admin")
    assert asyncio.run(checker(user)) is user

def test_learner_role_is_forbidden_from_admin_dependency():
    checker = require_roles("admin")
    user = User(role="learner")
    with pytest.raises(HTTPException) as error:
        asyncio.run(checker(user))
    assert error.value.status_code == 403
