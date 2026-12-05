from .storage import USERS

SESSION_KEY = 'username'


def get_username(request):
    username = request.session.get(SESSION_KEY)
    if username in USERS:
        return username
    return None


def log_in(request, username):
    request.session.cycle_key()
    request.session[SESSION_KEY] = username


def log_out(request):
    request.session.flush()
