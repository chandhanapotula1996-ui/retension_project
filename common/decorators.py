def safe_callback(fn):
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            print(f"Callback Exception: {e}")
            # logging.error(f"Callback Exception: {traceback.format_exc()}")
            raise  # bubble up to global handler
    return wrapper