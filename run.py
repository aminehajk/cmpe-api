"""
Script used to run the program.

Loguru usage with FastAPI seems to be inspired from :
https://pawamoy.github.io/posts/unify-logging-for-a-gunicorn-uvicorn-app/#uvicorn-only-version
"""

import logging
import os
import sys
from pathlib import Path

from loguru import logger
from uvicorn import Config, Server
from uvicorn.supervisors import ChangeReload

FALSE_VALUES = ("", "0", "no", "off", "false")
LOG_LEVEL = logging.getLevelName(os.environ.get("LOG_LEVEL", "debug").upper())
# LOG_LEVEL = 5
JSON_LOGS = os.environ.get("JSON_LOGS", "no").lower() not in FALSE_VALUES

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


class InterceptHandler(logging.Handler):
    """Intercept logs."""

    def emit(self, record: logging.LogRecord) -> None:
        """
        Re-emit the intercepted log with Loguru.

        Arguments:
            record: The log record.
        """
        # Get corresponding Loguru level if it exists
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        # Find caller from where originated the logged message
        frame, depth = logging.currentframe(), 2
        while frame.f_code.co_filename == logging.__file__:  # noqa: WPS609
            frame = frame.f_back  # type: ignore[assignment]
            depth += 1

        message = record.getMessage()

        # Conditionnal filter for probe requests
        is_probe_request = (
            "GET /docs" in message or "GET /status" in message or "GET /alive" in message or "GET /ready" in message
        )

        # Conditiionnal filter for SSO spécific requests
        is_rhsso_request = "sso-ei-rhsso" in message and ".well-known/openid-configuration" in message
        # Conditiionnal filter for SSO spécific requests
        is_rhbk_request = "rhbk.r-rsso.idp" in message and ".well-known/openid-configuration" in message

        # For DEBUG or INFO only
        if level in ["DEBUG", "INFO"]:
            # do NOT log probes requests
            if is_probe_request:
                return

            # do NOT log RHSSO requests
            if is_rhsso_request:
                return
            # do NOT log RHBK requests
            if is_rhbk_request:
                return

            # JWT filter
            jwt_related_messages = [
                "Fetching OpenID configuration",
                "Starting new HTTPS connection",
                "Refreshing signing keys",
                "Validating JWT from request",
                "Getting signing key for kid",
                "Decoding incoming token",
            ]

            # do NOT log JWT requests except in TRACE lecel
            if any(msg in message for msg in jwt_related_messages):
                return

        # Pour TRACE : laisse tout passer
        logger.opt(depth=depth, exception=record.exc_info).log(level, message)


def setup_logging(serialize=False):
    """
    Configure logging.

    Parameters:
        serialize: Whether to serialize logs to JSON.
    """
    # intercept everything at the root logger
    logging.root.handlers = [InterceptHandler()]
    logging.root.setLevel(LOG_LEVEL)

    # remove every other logger's handlers
    # and propagate to root logger
    for name in logging.root.manager.loggerDict.keys():
        logging.getLogger(name).handlers = []
        logging.getLogger(name).propagate = True

    # Masquer les logs de bibliothèques externes (sauf en TRACE)
    logging.getLogger("httpx").setLevel(logging.CRITICAL)
    logging.getLogger("urllib3").setLevel(logging.CRITICAL)
    logging.getLogger("urllib3.connectionpool").setLevel(logging.CRITICAL)
    logging.getLogger("authlib").setLevel(logging.CRITICAL)

    # configure loguru
    logger.configure(
        handlers=[{"sink": sys.stdout, "serialize": serialize, "level": LOG_LEVEL, "diagnose": LOG_LEVEL == "DEBUG"}]
    )


class FixedLoggingConfig(Config):
    """Subclass of uvicorn config that re-configures logging."""

    serialize_logs = False

    def configure_logging(self) -> None:  # noqa: D102
        super().configure_logging()
        setup_logging(self.serialize_logs)


def run(host="0.0.0.0", port=8080, log_level=LOG_LEVEL, json_logs=JSON_LOGS, reload=False):  # noqa: S104
    """Run the Uvicorn server.

    Parameters:
        host: The host to bind.
        port: The port to use.
        log_level: The log level.
        json_logs: Whether to serialize logs in JSON.
        reload: Whether to enable live-reload.
    """
    FixedLoggingConfig.serialize_logs = json_logs
    config = FixedLoggingConfig(
        "ei.cmpe.cmpe_api.app:app",
        host=host,
        port=port,
        log_level=log_level,
        reload=reload,
    )
    server = Server(config)
    setup_logging(serialize=json_logs)

    if reload:
        sock = config.bind_socket()
        ChangeReload(config, target=server.run, sockets=[sock]).run()
    else:
        server.run()


if __name__ == "__main__":
    run()
