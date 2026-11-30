import logging
from flask import Blueprint, jsonify, request, current_app

from utils.validators import validate_url
from services.downloader import extract_info, build_info_response, build_download_response

logger = logging.getLogger(__name__)
api_bp = Blueprint("api", __name__)


@api_bp.errorhandler(400)
def bad_request(error):
    return jsonify({"success": False, "error": "Requisição inválida."}), 400


@api_bp.errorhandler(404)
def not_found(error):
    return jsonify({"success": False, "error": " recurso não encontrado."}), 404


@api_bp.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"success": False, "error": "Método não permitido."}), 405


@api_bp.errorhandler(429)
def ratelimit_error(error):
    return (
        jsonify(
            {
                "success": False,
                "error": "Muitas requisições. Aguarde e tente novamente.",
            }
        ),
        429,
    )


@api_bp.errorhandler(500)
def internal_error(error):
    return jsonify({"success": False, "error": "Erro interno do servidor."}), 500


@api_bp.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "online"}), 200


@api_bp.route("/api/info", methods=["POST"])
def video_info():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "Corpo da requisição inválido."}), 400

    url = data.get("url")
    if not isinstance(url, str):
        return jsonify({"success": False, "error": "URL é obrigatória."}), 400
    url = url.strip()
    is_valid, error_msg = validate_url(url)
    if not is_valid:
        return jsonify({"success": False, "error": error_msg}), 400

    timeout = current_app.config.get("YT_DLP_TIMEOUT", 30)

    try:
        info = extract_info(url, timeout=timeout)
        response = build_info_response(info)
        return jsonify(response), 200
    except Exception as exc:
        logger.exception("Erro ao processar /api/info para URL: %s", url)
        return _handle_extract_error(exc)


@api_bp.route("/api/download", methods=["POST"])
def video_download():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "Corpo da requisição inválido."}), 400

    url = data.get("url")
    format_id = data.get("format_id")
    if not isinstance(url, str):
        return jsonify({"success": False, "error": "URL é obrigatória."}), 400
    if not isinstance(format_id, str):
        return jsonify({"success": False, "error": "format_id é obrigatório."}), 400

    url = url.strip()
    format_id = format_id.strip()

    is_valid, error_msg = validate_url(url)
    if not is_valid:
        return jsonify({"success": False, "error": error_msg}), 400

    if not format_id:
        return jsonify({"success": False, "error": "format_id é obrigatório."}), 400

    timeout = current_app.config.get("YT_DLP_TIMEOUT", 30)

    try:
        info = extract_info(url, timeout=timeout)
        response = build_download_response(info, format_id)
        return jsonify(response), 200 if response["success"] else 422
    except Exception as exc:
        logger.exception("Erro ao processar /api/download para URL: %s", url)
        return _handle_extract_error(exc)


def _handle_extract_error(exc: Exception):
    msg = str(exc).lower()

    if "private video" in msg:
        return jsonify({"success": False, "error": "Vídeo privado."}), 403
    if "video unavailable" in msg or "no video" in msg:
        return jsonify({"success": False, "error": "Vídeo indisponível."}), 404
    if "age" in msg or "restricted" in msg:
        return jsonify({"success": False, "error": "Vídeo com restrição de idade."}), 403
    if "copyright" in msg:
        return jsonify({"success": False, "error": "Vídeo bloqueado por copyright."}), 403
    if "timeout" in msg:
        return jsonify({"success": False, "error": "Tempo limite excedido."}), 504
    if "network" in msg or "connection" in msg or "http error" in msg:
        return jsonify({"success": False, "error": "Erro de rede."}), 502

    return jsonify({"success": False, "error": "Erro ao processar vídeo."}), 500
