import logging
import sys

from flask import Flask
from flask_cors import CORS
from flasgger import Swagger

from config import get_config
from routes.api import api_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config())

    _configure_logging(app)
    _configure_extensions(app)
    _configure_blueprints(app)
    _configure_error_handlers(app)

    return app


def _configure_logging(app: Flask) -> None:
    level = getattr(logging, app.config.get("LOG_LEVEL", "INFO"), logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    app.logger.addHandler(handler)
    app.logger.setLevel(level)

    logging.getLogger("yt_dlp").setLevel(logging.WARNING)


def _configure_extensions(app: Flask) -> None:
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    if app.config.get("SWAGGER_ENABLED", True):
        Swagger(
            app,
            template={
                "info": {
                    "title": "Video Download API",
                    "description": "API para extração de links de download de vídeos usando yt-dlp.",
                    "version": "1.0.0",
                },
                "schemes": ["http", "https"],
            },
        )

    if app.config.get("RATELIMIT_ENABLED", True):
        try:
            from flask_limiter import Limiter
            from flask_limiter.util import get_remote_address

            Limiter(
                app=app,
                key_func=get_remote_address,
                storage_uri=app.config["RATELIMIT_STORAGE_URL"],
                strategy=app.config["RATELIMIT_STRATEGY"],
                default_limits=["30 per minute"],
            )
        except ImportError:
            app.logger.warning("flask-limiter não instalado; rate limiting desabilitado.")


def _configure_blueprints(app: Flask) -> None:
    app.register_blueprint(api_bp)


def _configure_error_handlers(app: Flask) -> None:
    @app.errorhandler(413)
    def request_entity_too_large(error):
        return {"success": False, "error": "Corpo da requisição muito grande."}, 413

    @app.errorhandler(Exception)
    def unhandled_exception(error):
        app.logger.exception("Exceção não tratada: %s", error)
        return {"success": False, "error": "Erro interno do servidor."}, 500


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000)
