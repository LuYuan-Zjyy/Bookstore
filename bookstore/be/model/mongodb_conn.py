import logging
import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import threading


class MongoDBStore:
    def __init__(self, connection_string="mongodb://localhost:27017/", database_name="bookstore"):
        self.connection_string = connection_string
        self.database_name = database_name
        self.client = None
        self.db = None
        self.connect()

    def connect(self):
        """连接到MongoDB数据库"""
        try:
            self.client = MongoClient(self.connection_string)
            # 测试连接
            self.client.admin.command('ping')
            self.db = self.client[self.database_name]
            logging.info(f"成功连接到MongoDB数据库: {self.database_name}")
            self.init_collections()
        except ConnectionFailure as e:
            logging.error(f"无法连接到MongoDB: {e}")
            raise

    def init_collections(self):
        """初始化MongoDB集合（相当于SQLite的表）"""
        try:
            # 用户集合
            if 'users' not in self.db.list_collection_names():
                self.db.create_collection('users')
                # 创建索引
                self.db.users.create_index("user_id", unique=True)
                self.db.users.create_index("token")

            # 用户商店关系集合
            if 'user_stores' not in self.db.list_collection_names():
                self.db.create_collection('user_stores')
                self.db.user_stores.create_index([("user_id", 1), ("store_id", 1)], unique=True)

            # 商店商品集合
            if 'store_books' not in self.db.list_collection_names():
                self.db.create_collection('store_books')
                self.db.store_books.create_index([("store_id", 1), ("book_id", 1)], unique=True)

            # 订单集合
            if 'orders' not in self.db.list_collection_names():
                self.db.create_collection('orders')
                self.db.orders.create_index("order_id", unique=True)
                self.db.orders.create_index("user_id")
                self.db.orders.create_index("store_id")

            # 订单详情集合
            if 'order_details' not in self.db.list_collection_names():
                self.db.create_collection('order_details')
                self.db.order_details.create_index([("order_id", 1), ("book_id", 1)], unique=True)

            # 图书信息集合
            if 'books' not in self.db.list_collection_names():
                self.db.create_collection('books')
                self.db.books.create_index("id", unique=True)
                # 为搜索功能创建文本索引
                self.db.books.create_index([
                    ("title", "text"),
                    ("author", "text"),
                    ("tags", "text"),
                    ("book_intro", "text"),
                    ("content", "text")
                ])

            logging.info("MongoDB集合初始化完成")
        except Exception as e:
            logging.error(f"初始化MongoDB集合时出错: {e}")
            raise

    def get_db(self):
        """获取数据库实例"""
        return self.db

    def close(self):
        """关闭数据库连接"""
        if self.client:
            self.client.close()


# 全局数据库实例
database_instance: MongoDBStore = None
init_completed_event = threading.Event()


def init_database(connection_string="mongodb://localhost:27017/", database_name="bookstore"):
    """初始化MongoDB数据库"""
    global database_instance
    database_instance = MongoDBStore(connection_string, database_name)
    init_completed_event.set()


def get_db():
    """获取数据库实例"""
    global database_instance
    if database_instance is None:
        raise RuntimeError("数据库未初始化，请先调用 init_database()")
    return database_instance.get_db()


def get_db_conn():
    """为了兼容现有代码，提供get_db_conn方法"""
    return get_db()
