import os
from dotenv import load_dotenv

try:
    load_dotenv()
    base_url = os.getenv("API_URL")
    api_key = os.getenv("API_KEY")
    api_login = os.getenv("API_LOGIN")
    api_password = os.getenv("API_PASSWORD")
except EnvironmentError as ex:
    print(ex)