"""Fake credentials that a client sends in its own request coordinates."""

GOOGLE_DRIVE_CREDENTIALS = {
    "client_id": "id",
    "project_id": "project",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_secret": "client-secret",
    "redirect_uris": ["http://localhost"],
}

GOOGLE_SERVICE_ACCOUNT_KEY = {
    "project_id": "project",
    "private_key_id": "key-id",
    "private_key": "private-key",
    "client_email": "sa@project.iam.gserviceaccount.com",
    "client_id": "1",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/sa",
    "universe_domain": "googleapis.com",
}
