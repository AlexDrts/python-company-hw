from .auth import get_username


def current_user(request):
    return {'current_username': get_username(request)}
