import os, pytest, httpx
BASE=os.getenv('ADSS_TEST_URL')
@pytest.fixture
def client():
    if not BASE: pytest.skip('Set ADSS_TEST_URL to isolated test server')
    with httpx.Client(base_url=BASE,timeout=10) as c: yield c

def test_operator_forbidden(client):
    token=os.getenv('ADSS_TEST_OPERATOR_TOKEN'); path=os.getenv('ADSS_TEST_ADMIN_PATH')
    if not token or not path: pytest.skip('Configure test operator token and admin-only endpoint')
    assert client.get(path,headers={'Authorization':f'Bearer {token}'}).status_code==403

def test_admin_allowed(client):
    token=os.getenv('ADSS_TEST_ADMIN_TOKEN'); path=os.getenv('ADSS_TEST_ADMIN_PATH')
    if not token or not path: pytest.skip('Configure test admin token and admin-only endpoint')
    assert client.get(path,headers={'Authorization':f'Bearer {token}'}).status_code==200
