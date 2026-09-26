import json
import os


def user_signup():
    username = input("Enter username:")
    mobile = input("Enter Mobile Number:")
    Email = input("Enter Email:")
    Address = input("Enter Address:")
    Education = input("Enter Highest Education:")
    skills = input("Enter skills:")
    Experience = input("Enter Experience:")
    Achievements = input("Enter Achievements:")
    password = input("Enter password:")
    confirm_password = input("confirm password:")

    if password == confirm_password:
        # ensure data directory exists (workspace-level `data/`)
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        data_dir = os.path.join(base_dir, 'data')
        os.makedirs(data_dir, exist_ok=True)

        creds_path = os.path.join(data_dir, 'credentials.json')
        creds = {
            'username': username,
            'password': password,
            'mobile': mobile,
            'email': Email,
            'address': Address,
            'education': Education,
            'skills': skills,
            'experience': Experience,
            'achievements': Achievements,
        }
        with open(creds_path, 'w', encoding='utf-8') as f:
            json.dump(creds, f)

        print("User details saved successfully")
        return username, password
    else:
        print("Please check your password and confirm password are same.")
        return None, None


if __name__ == "__main__":
    user_signup()
