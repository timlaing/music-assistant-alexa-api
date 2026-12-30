import runpy
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ADDON = ROOT / "music-assistant-alexa-api"


def test_addon_option_contract():
    config = yaml.safe_load((ADDON / "config.yaml").read_text())
    labels = yaml.safe_load((ADDON / "translations/en.yaml").read_text())[
        "configuration"
    ]
    assert config["slug"] == "ma_alexa_api"
    assert config["arch"] == ["aarch64", "amd64"]
    assert "aws_default_region" not in config["schema"]
    assert config["schema"]["api_password"] == "password?"
    assert config["schema"]["ma_api_token"] == "password?"
    assert "migration only" in labels["api_password"]["name"]
    assert set(config.get("schema", {})) <= set(labels)
    entrypoint = (ADDON / "rootfs/usr/local/bin/entrypoint.sh").read_text()
    assert "PORT=5000" in entrypoint
    assert "bashio::addon.port" not in entrypoint
    assert "--workers 1 --worker-class gthread --threads 8" in entrypoint
    assert '--bind "0.0.0.0:${PORT}"' in entrypoint
    assert '--bind "0.0.0.0:8099"' in entrypoint
    assert '--bind "[::]:${PORT}"' in entrypoint
    assert '--bind "[::]:8099"' in entrypoint
    assert "/data/.ask" in entrypoint
    assert "/data/device_players.json" in entrypoint
    assert 'log.info "Password' not in entrypoint


def test_runtime_is_pinned():
    build = yaml.safe_load((ADDON / "build.yaml").read_text())
    # Both arches share the multi-arch skill release image, pinned by tag and
    # digest, and the Dockerfile default must stay in sync with build.yaml.
    assert all("@sha256:" in image for image in build["build_from"].values())
    assert all(
        image.startswith("ghcr.io/timlaing/music-assistant-skill:v")
        for image in build["build_from"].values()
    )
    assert len(set(build["build_from"].values())) == 1
    dockerfile = (ADDON / "Dockerfile").read_text()
    assert f"ARG BUILD_FROM={build['build_from']['aarch64']}" in dockerfile
    # The add-on layer only adds the server on top of the skill image.
    assert "gunicorn==26.2.0" in dockerfile


def test_personal_deployment_option_and_logging_contract():
    config = yaml.safe_load((ADDON / "config.yaml").read_text())
    assert set(config["schema"]) == {
        "skill_certificate_type",
        "skill_hostname",
        "api_password",
        "ma_api_url",
        "api_username",
        "enable_apl",
        "ma_api_token",
        "ma_hostname",
        "lwa_client_id",
        "lwa_client_secret",
        "locale",
        "skip_url_validation",
    }
    assert config["ingress"]
    assert config.get("ingress_port", 8099) == 8099
    assert config["ingress_entry"] == "status"
    # Supervisor appends the configured entry to an ingress URL ending in /.
    assert "/api/hassio_ingress/session/" + config["ingress_entry"] == (
        "/api/hassio_ingress/session/status"
    )
    assert "8099/tcp" not in config["ports"]
    assert "webui" not in config
    # The Alexa skill ID is chosen in Web UI -> Setup and enforced from
    # /data/skill-access.json, not via a Supervisor option or SKILL_ID env.
    assert "skill_id" not in config["schema"]
    assert "skill_id" not in config["options"]
    entrypoint = (ADDON / "rootfs/usr/local/bin/entrypoint.sh").read_text()
    assert "/data/app-settings.json" in entrypoint
    assert "bashio::config" not in entrypoint
    assert "AWS_DEFAULT_REGION" not in entrypoint
    assert "SKILL_ID" not in entrypoint
    assert "/data/skill-deployment.json" in entrypoint
    assert '--bind "[::]:${PORT}"' in entrypoint
    assert '--bind "[::]:8099"' in entrypoint
    log_format = (ADDON / "gunicorn.conf.py").read_text()
    assert "%(U)s" in log_format
    assert "%(r)s" not in log_format


def test_skill_id_restriction_is_documented_as_ui_selected():
    docs = (ADDON / "DOCS.md").read_text()
    site_docs = (ROOT / "docs/configuration.md").read_text()
    for text in (docs, site_docs):
        assert "Web UI → Setup" in text
        assert "/data/skill-access.json" in text
        assert "applicationId" in text


def test_gunicorn_disables_keepalive():
    # Parse the effective config: a commented-out zero must not pass while a
    # live assignment sets keepalive to something else (issue #55).
    config = runpy.run_path(str(ADDON / "gunicorn.conf.py"))
    assert config["keepalive"] == 0
