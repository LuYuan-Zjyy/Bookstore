# cli.py
import argparse
from base_user import BaseUser
from buyer import Buyer
from seller import Seller

def main():
    parser = argparse.ArgumentParser(description="书店用户命令行工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 注册命令
    register = subparsers.add_parser("register")
    register.add_argument("-i", "--user_id")
    register.add_argument("-p", "--password")
    register.add_argument("-t", "--type", choices=["buyer", "seller"])

    # 买家充值命令
    recharge = subparsers.add_parser("recharge")
    recharge.add_argument("-i", "--user_id")
    recharge.add_argument("-p", "--password")
    recharge.add_argument("-a", "--amount", type=int)

    # 卖家创建店铺命令
    create_store = subparsers.add_parser("create_store")
    create_store.add_argument("-i", "--user_id")
    create_store.add_argument("-p", "--password")
    create_store.add_argument("-n", "--name")
    
    # 查看用户列表命令
    list_users = subparsers.add_parser("list_users")

    args = parser.parse_args()

    if args.command == "register":
        if args.type == "buyer":
            user = Buyer(args.user_id, args.password)
        else:
            user = Seller(args.user_id, args.password)
        user.register()
    elif args.command == "recharge":
        # 先登录，再调用充值
        user = BaseUser.login(args.user_id, args.password)
        if isinstance(user, Buyer):
            user.recharge(args.amount)
    elif args.command == "create_store":
        # 先登录，再调用创建店铺
        user = BaseUser.login(args.user_id, args.password)
        if isinstance(user, Seller):
            user.create_store(args.name)
    elif args.command == "list_users":
        # 查看所有用户
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017/")
        db = client["bookstore"]
        users_collection = db["users"]
        
        print("=== 用户列表 ===")
        users = users_collection.find({}, {"password": 0})  # 不显示密码
        for user in users:
            print(f"用户ID: {user['user_id']}")
            print(f"用户类型: {user['user_type']}")
            print(f"余额: {user.get('balance', 0)}")
            print("-" * 30)
        
        client.close()

if __name__ == "__main__":
    main()