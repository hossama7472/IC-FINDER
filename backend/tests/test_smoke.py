from io import BytesIO

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_and_root():
    assert client.get('/health').status_code == 200
    root = client.get('/')
    assert root.status_code == 200
    assert 'text/html' in root.headers.get('content-type', '')


def test_signup_otp_login_flow():
    phone = '+12025550123'
    password = 'StrongPass#123'

    signup = client.post('/api/v1/auth/signup', json={"phone_number": phone, "password": password})
    assert signup.status_code in (200, 409)

    send_otp = client.post('/api/v1/auth/otp/send', params={"phone_number": phone})
    assert send_otp.status_code == 200
    otp = send_otp.json()['otp_for_dev_only']

    verify = client.post('/api/v1/auth/otp/verify', json={"phone_number": phone, "otp_code": otp})
    assert verify.status_code == 200

    login = client.post('/api/v1/auth/login', json={"phone_number": phone, "password": password})
    assert login.status_code == 200
    token = login.json()['access_token']

    # user should still be inactive before payment approval
    fake_img = BytesIO(b'not-an-image')
    scan = client.post(
        '/api/v1/recognition/scan',
        files={"image": ("board.jpg", fake_img, "image/jpeg")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert scan.status_code == 403
