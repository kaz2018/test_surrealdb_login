import os
import certifi
os.environ['SSL_CERT_FILE'] = certifi.where()

from dotenv import load_dotenv, find_dotenv
from surrealdb import Surreal

load_dotenv(find_dotenv())

URL = os.getenv("SURREAL_URL")
NS  = os.getenv("SURREAL_NS")
DB  = os.getenv("SURREAL_DB")


def register(email: str, password: str):
    with Surreal(URL) as db:
        db.use(NS, DB)
        token = db.signup({
            "access": "account",
            "namespace": NS,
            "database": DB,
            "variables": {
                "email": email,
                "password": password,
            },
        })
    print("登録成功!")
    print(f"token: {token[:40]}...")


def login(email: str, password: str):
    with Surreal(URL) as db:
        db.use(NS, DB)
        token = db.signin({
            "access": "account",
            "namespace": NS,
            "database": DB,
            "variables": {
                "email": email,
                "password": password,
            },
        })
        user = db.info()
    print("ログイン成功!")
    print(f"token: {token[:40]}...")
    print(f"user:  {user}")


def main():
    print("=== SurrealDB ログインテスト ===")
    print("1. 新規登録")
    print("2. ログイン")
    print("q. 終了")

    choice = input("\n選択: ").strip()

    if choice == "q":
        return

    email    = input("email: ").strip()
    password = input("password: ").strip()

    if choice == "1":
        register(email, password)
    elif choice == "2":
        login(email, password)
    else:
        print("無効な選択です")


if __name__ == "__main__":
    main()
