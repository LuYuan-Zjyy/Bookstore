import logging
import os
import sqlite3 as sqlite
import threading
from .mongodb_conn import init_database as init_mongodb, get_db_conn as get_mongodb_conn


class Store:
    database: str

    def __init__(self, db_path):
        self.database = os.path.join(db_path, "be.db")
        self.init_tables()

    def init_tables(self):
        try:
            conn = self.get_db_conn()
            conn.execute(
                "CREATE TABLE IF NOT EXISTS user ("
                "user_id TEXT PRIMARY KEY, password TEXT NOT NULL, "
                "balance INTEGER NOT NULL, token TEXT, terminal TEXT);"
            )

            conn.execute(
                "CREATE TABLE IF NOT EXISTS user_store("
                "user_id TEXT, store_id, PRIMARY KEY(user_id, store_id));"
            )

            conn.execute(
                "CREATE TABLE IF NOT EXISTS store( "
                "store_id TEXT, book_id TEXT, book_info TEXT, stock_level INTEGER,"
                " PRIMARY KEY(store_id, book_id))"
            )

            conn.execute(
                "CREATE TABLE IF NOT EXISTS new_order( "
                "order_id TEXT PRIMARY KEY, user_id TEXT, store_id TEXT)"
            )

            conn.execute(
                "CREATE TABLE IF NOT EXISTS new_order_detail( "
                "order_id TEXT, book_id TEXT, count INTEGER, price INTEGER,  "
                "PRIMARY KEY(order_id, book_id))"
            )

            conn.commit()
        except sqlite.Error as e:
            logging.error(e)
            conn.rollback()

    def get_db_conn(self) -> sqlite.Connection:
        return sqlite.connect(self.database)


database_instance: Store = None
# global variable for database sync
init_completed_event = threading.Event()


def init_database(db_path, use_mongodb=True):
    """
    初始化数据库
    Args:
        db_path: 数据库路径（SQLite模式使用）
        use_mongodb: 是否使用MongoDB（默认True）
    """
    global database_instance
    
    if use_mongodb:
        # 使用MongoDB
        init_mongodb()
        database_instance = None  # MongoDB模式下不需要Store实例
    else:
        # 使用SQLite（兼容模式）
        database_instance = Store(db_path)


def get_db_conn():
    """
    获取数据库连接
    优先使用MongoDB，如果未初始化则回退到SQLite
    """
    global database_instance
    
    try:
        # 尝试获取MongoDB连接
        return get_mongodb_conn()
    except RuntimeError:
        # MongoDB未初始化，使用SQLite
        if database_instance is None:
            raise RuntimeError("数据库未初始化，请先调用 init_database()")
        return database_instance.get_db_conn()
