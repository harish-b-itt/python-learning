from functools import wraps


def log_action(func):
    """Print the name of an operation before it runs."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        print("\nDoing:", func.__name__)
        return func(*args, **kwargs)

    return wrapper
