"""
Pytest Configuration and Fixtures
Shared test fixtures and configuration.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from typing import Generator

from app.database import Base, get_db
from app.main import app


# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session() -> Generator:
    """Create a fresh database session for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session) -> Generator:
    """Create a test client with database override"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def sample_vote_data():
    """Sample vote data for testing"""
    return {
        "contestant_last_name": "Smith"
    }


@pytest.fixture
def mock_redis(monkeypatch):
    """Mock Redis client for testing"""
    class MockRedis:
        def __init__(self):
            self.data = {}
        
        async def ping(self):
            return True
        
        async def zremrangebyscore(self, key, min_score, max_score):
            # Remove entries where score < min_score or score > max_score
            removed = 0
            keys_to_remove = []
            for k, score in self.data.items():
                if isinstance(k, tuple):
                    if k[0] == key:
                        if score < min_score or score > max_score:
                            keys_to_remove.append(k)
            for k in keys_to_remove:
                self.data.pop(k, None)
                removed += 1
            return removed
        
        async def zcard(self, key):
            # Count entries for this key
            count = 0
            for k in self.data.keys():
                if isinstance(k, tuple) and k[0] == key:
                    count += 1
            return count
        
        async def zadd(self, key, mapping):
            # Add entries to sorted set
            count = 0
            for member, score in mapping.items():
                self.data[(key, member)] = score
                count += 1
            return count
        
        async def expire(self, key, seconds):
            return True
        
        async def zrange(self, key, start, end, withscores=False):
            # Get range of entries
            entries = []
            for k, score in self.data.items():
                if isinstance(k, tuple) and k[0] == key:
                    entries.append((k[1], score))
            entries.sort(key=lambda x: x[1])
            result = entries[start:end+1] if end >= 0 else entries[start:]
            if withscores:
                return [(member, score) for member, score in result]
            return [member for member, score in result]
        
        async def pipeline(self):
            return MockPipeline(self.data)
        
        async def close(self):
            pass
    
    class MockPipeline:
        def __init__(self, data):
            self.data = data
            self.commands = []
        
        def zremrangebyscore(self, key, min_score, max_score):
            self.commands.append(('zremrangebyscore', key, min_score, max_score))
            return self
        
        def zcard(self, key):
            self.commands.append(('zcard', key))
            return self
        
        def zadd(self, key, mapping):
            self.commands.append(('zadd', key, mapping))
            return self
        
        def expire(self, key, seconds):
            self.commands.append(('expire', key, seconds))
            return self
        
        async def execute(self):
            results = []
            mock_redis = MockRedis()
            mock_redis.data = self.data
            for cmd in self.commands:
                if cmd[0] == 'zremrangebyscore':
                    result = await mock_redis.zremrangebyscore(cmd[1], cmd[2], cmd[3])
                    results.append(result)
                elif cmd[0] == 'zcard':
                    result = await mock_redis.zcard(cmd[1])
                    results.append(result)
                elif cmd[0] == 'zadd':
                    result = await mock_redis.zadd(cmd[1], cmd[2])
                    results.append(result)
                elif cmd[0] == 'expire':
                    result = await mock_redis.expire(cmd[1], cmd[2])
                    results.append(result)
            return results
    
    mock = MockRedis()
    monkeypatch.setattr("app.redis_client.redis_client", mock)
    monkeypatch.setattr("app.redis_client.get_redis", lambda: mock)
    return mock

