import os
import json
from Sign_up import user_signup


def _credentials_path():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    return os.path.join(base_dir, 'data', 'credentials.json')


def load_credentials():
    path = _credentials_path()
    if not os.path.exists(path):
        return None
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def user_login():
    username = input("Enter username:")
    password = input("Enter password:")

    creds = load_credentials()
    if creds is None:
        print("No registered user found. Please run signup first.")
        # offer to run signup now
        choice = input("Run signup now? (y/N):").strip().lower()
        if choice == 'y':
            reg_username, reg_password = user_signup()
            if reg_username is None:
                print("Signup failed. Aborting login.")
                return
            creds = {'username': reg_username, 'password': reg_password}
        else:
            return

    if username == creds.get('username') and password == creds.get('password'):
        print("Login successful!")
    else:
        print("Invalid username or password.")


if __name__ == "__main__":
    user_login()

if __name__ == "__main__":
    user_login()