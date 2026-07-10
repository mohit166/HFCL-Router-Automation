from functools import wraps
from flask import session, redirect, url_for

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):

        if "user" not in session:
            return redirect(url_for("login"))

        return f(*args, **kwargs)

    return wrapper


def roles_required(*roles):

    def decorator(f):

        @wraps(f)
        def wrapper(*args, **kwargs):

            if "user" not in session:
                return redirect(url_for("login"))

            if session.get("role") not in roles:
                return "Access Denied", 403

            return f(*args, **kwargs)

        return wrapper

    return decorator
