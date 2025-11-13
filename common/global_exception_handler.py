# common/global_exception_handler.py
import traceback
from flask import jsonify
from common.logger import get_logger

logger = get_logger(__name__)

def handle_global_exception(exc: Exception):
    """Logs and returns a standard error response"""
    stack_trace = traceback.format_exc()
    logger.error(f"Unhandled Exception: {exc}\n{stack_trace}")
    return jsonify({"error": str(exc)}), 500
