# 首先设置用户权限、买家、卖家三类接口
# 推荐使用继承架构，因为一个用户可能既是买家又是卖家，但是都需要基础的注册登录过程。

from pymongo import MongoClient
from bson.objectid import ObjectId
import hashlib  # 用于密码加密存储（不能明文存密码）

client = MongoClient("mongodb://localhost:27017/")
db = client["bookstore"]  # 数据库名
users_collection = db["users"]  # 存储用户的集合

class BaseUser:
    def __init__(self, user_id, password, user_type):
        self.user_id = user_id
        self.password = self._encrypt_password(password)  # 密码加密存储
        self.user_type = user_type

    @staticmethod
    # 密码加密存储
    def _encrypt_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

    def register(self):
        if users_collection.find_one({"user_id": self.user_id}):
            print(f"用户 {self.user_id} 已存在，请重新注册")
            return False
        users_collection.insert_one({
            "user_id": self.user_id,
            "password": self.password,
            "user_type": self.user_type
        })
        print(f"用户 {self.user_id} 注册成功")
        return True

    @classmethod
    def login(cls, user_id, password):
        encrypted_pwd = cls._encrypt_password(password)
        user_data = users_collection.find_one({
            "user_id": user_id,
            "password": encrypted_pwd
        })
        if not user_data:
            print("登录失败：账号或密码错误")
            return None
        
        if user_data["user_type"] == "buyer":
            from buyer import Buyer  
            return Buyer(user_id, password)
        elif user_data["user_type"] == "seller":
            from seller import Seller  
            return Seller(user_id, password)
        else:
            print(f"未知的用户类型: {user_data['user_type']}")
            return None

    def logout(self):
        print(f"{self.user_type} {self.user_id} 已登出")
        return True

    def delete_account(self):
        result = users_collection.delete_one({
            "user_id": self.user_id,
            "password": self.password
        })
        if result.deleted_count == 1:
            print(f"{self.user_type} {self.user_id} 已注销")
            return True
        print("注销失败：账号或密码错误")
        return False