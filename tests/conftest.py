import os

os.environ.setdefault("JWT_SECRET_KEY", "local-test-secret-key-at-least-32-characters-long")
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://test:test@localhost:5432/test")
