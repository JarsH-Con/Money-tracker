import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import text

load_dotenv()

test_url = os.getenv('TEST_DATABASE_URL')
if not test_url:
    raise RuntimeError('TEST_DATABASE_URL is missing. Add it to your .env file.')
if not test_url.rsplit('/', 1)[-1].endswith('_test'):
    raise RuntimeError('Safety stop: the test database name must end with _test.')

# Point the whole app at the TEST database before anything imports it.
os.environ['DATABASE_URL'] = test_url

from database import Base, engine  # noqa: E402
import models  # noqa: E402,F401


@pytest.fixture(scope='session', autouse=True)
def create_tables():
    Base.metadata.create_all(engine)
    yield


@pytest.fixture(autouse=True)
def clean_tables():
    with engine.begin() as conn:
        conn.execute(text('TRUNCATE TABLE transactions RESTART IDENTITY'))
    yield