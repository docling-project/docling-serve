import pytest

from docling_jobkit.config.target_config import S3PresignedConfig
from docling_jobkit.connectors.s3.helper import get_s3_connection

from docling_serve import orchestrator_factory


def _configure_s3(
    monkeypatch, *, access_key: str | None = "", secret_key: str | None = ""
):
    settings = orchestrator_factory.docling_serve_settings
    monkeypatch.setattr(settings, "artifact_storage_enabled", True)
    monkeypatch.setattr(settings, "artifact_storage_backend", "s3")
    monkeypatch.setattr(settings, "artifact_storage_endpoint", "s3.example.com")
    monkeypatch.setattr(settings, "artifact_storage_region", "us-east-2")
    monkeypatch.setattr(settings, "artifact_storage_bucket", "bucket-a")
    monkeypatch.setattr(settings, "artifact_storage_access_key", access_key)
    monkeypatch.setattr(settings, "artifact_storage_secret_key", secret_key)


def test_build_presigned_config_passes_static_keys(monkeypatch):
    _configure_s3(monkeypatch, access_key="key-a", secret_key="secret-a")

    config = orchestrator_factory._build_presigned_config()

    assert isinstance(config, S3PresignedConfig)
    assert config.s3_coords.access_key == "key-a"
    assert config.s3_coords.secret_key == "secret-a"


def test_build_presigned_config_uses_none_when_keys_are_unset(monkeypatch):
    _configure_s3(monkeypatch)

    config = orchestrator_factory._build_presigned_config()

    assert isinstance(config, S3PresignedConfig)
    assert config.s3_coords.access_key is None
    assert config.s3_coords.secret_key is None


@pytest.mark.parametrize(
    ("access_key", "secret_key"),
    [("key-a", ""), ("", "secret-a")],
)
def test_build_presigned_config_rejects_a_single_static_key(
    monkeypatch, access_key, secret_key
):
    _configure_s3(monkeypatch, access_key=access_key, secret_key=secret_key)

    with pytest.raises(ValueError, match="ARTIFACT_STORAGE_ACCESS_KEY"):
        orchestrator_factory._build_presigned_config()


def test_unset_keys_reach_boto3_default_credential_chain(monkeypatch):
    """The None keys must stop the empty-string credentials from reaching boto3.

    Web-identity credentials arrive through the default chain. This test sets
    the environment variables that the chain reads and checks that the client
    signs with them. Without the fix, boto3 would sign with empty strings.
    """
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "ambient-key")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "ambient-secret")
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    _configure_s3(monkeypatch)

    config = orchestrator_factory._build_presigned_config()
    assert isinstance(config, S3PresignedConfig)
    client, _resource = get_s3_connection(config.s3_coords)
    try:
        url = client.generate_presigned_url(
            "get_object",
            Params={"Bucket": "bucket-a", "Key": "converted/a.json"},
            ExpiresIn=60,
        )
    finally:
        client.close()

    assert "X-Amz-Credential=ambient-key%2F" in url
