from django.contrib.auth.hashers import check_password, make_password

USERS = {}


def create_user(username, email, password):
    USERS[username] = {'email': email, 'password': make_password(password)}


def user_exists(username):
    return username.lower() in {name.lower() for name in USERS}


def authenticate(username, password):
    user = USERS.get(username)
    return user is not None and check_password(password, user['password'])
