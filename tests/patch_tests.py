import re

with open('tests/test_findora.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add helper after TEST_DB env setup
helper = '''
import gc as _gc
import time as _time

def _safe_remove_db():
    _gc.collect()
    for suffix in ['', '-wal', '-shm']:
        p = TEST_DB + suffix
        for _ in range(5):
            try:
                if os.path.exists(p):
                    os.remove(p)
                break
            except PermissionError:
                _time.sleep(0.3)

'''

insert_marker = 'os.environ["FINDORA_DB_PATH"] = TEST_DB'
content = content.replace(insert_marker, insert_marker + '\n' + helper, 1)

# Fix fixture
old_fixture = '''@pytest.fixture(autouse=True)
def fresh_db():
    """Reset database before each test."""
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    initialize_database()
    yield
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)'''

new_fixture = '''@pytest.fixture(autouse=True)
def fresh_db():
    """Reset database before each test."""
    _safe_remove_db()
    initialize_database()
    yield
    _safe_remove_db()'''

content = content.replace(old_fixture, new_fixture, 1)

# Fix main block removes (indented 4 spaces)
content = re.sub(
    r'    if os\.path\.exists\(TEST_DB\):\n        os\.remove\(TEST_DB\)',
    '    _safe_remove_db()',
    content
)
# Fix main block removes (indented 12 spaces)
content = re.sub(
    r'            if os\.path\.exists\(TEST_DB\):\n                os\.remove\(TEST_DB\)',
    '            _safe_remove_db()',
    content
)

with open('tests/test_findora.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('Patch applied successfully')
