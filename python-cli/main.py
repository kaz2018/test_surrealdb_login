import os
import certifi
os.environ['SSL_CERT_FILE'] = certifi.where()

from dotenv import load_dotenv, find_dotenv
from surrealdb import Surreal

load_dotenv(find_dotenv())

URL = os.getenv("SURREAL_URL")
NS  = os.getenv("SURREAL_NS")
DB  = os.getenv("SURREAL_DB")


def login(user_id: str, password: str):
    with Surreal(URL) as db:
        db.use(NS, DB)
        token = db.signin({
            "access": "user",
            "namespace": NS,
            "database": DB,
            "variables": {
                "user_id": user_id,
                "password": password,
            },
        })
        user = db.info()
    print("ログイン成功!")
    print(f"token: {token[:40]}...")
    print(f"user:  {user}")


def main():
    print("=== SurrealDB ログインテスト ===")
    print("1. ログイン")
    print("q. 終了")

    choice = input("\n選択: ").strip()

    if choice == "q":
        return

    user_id  = input("user_id: ").strip()
    password = input("password: ").strip()

    if choice == "1":
        login(user_id, password)
    else:
        print("無効な選択です")


if __name__ == "__main__":
    main()
