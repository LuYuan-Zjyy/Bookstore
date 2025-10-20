from be.model import store


class DBConn:
    def __init__(self):
        """优先使用MongoDB，失败则回退到SQLite。"""
        self.use_mongodb = False
        try:
            # 初始化MongoDB连接（若未初始化会在store.init_database中完成）
            from be.model.mongodb_conn import get_db  # 延迟导入

            self.db = get_db()
            self.use_mongodb = True
        except Exception:
            # 回退到SQLite
            self.conn = store.get_db_conn()
            self.use_mongodb = False

    def user_id_exist(self, user_id):
        if self.use_mongodb:
            user = self.db.users.find_one({"user_id": user_id})
            return user is not None
        cursor = self.conn.execute(
            "SELECT user_id FROM user WHERE user_id = ?;", (user_id,)
        )
        row = cursor.fetchone()
        return row is not None

    def book_id_exist(self, store_id, book_id):
        if self.use_mongodb:
            doc = self.db.store_books.find_one({
                "store_id": store_id,
                "book_id": book_id,
            })
            return doc is not None
        cursor = self.conn.execute(
            "SELECT book_id FROM store WHERE store_id = ? AND book_id = ?;",
            (store_id, book_id),
        )
        row = cursor.fetchone()
        return row is not None

    def store_id_exist(self, store_id):
        if self.use_mongodb:
            rel = self.db.user_stores.find_one({"store_id": store_id})
            return rel is not None
        cursor = self.conn.execute(
            "SELECT store_id FROM user_store WHERE store_id = ?;", (store_id,)
        )
        row = cursor.fetchone()
        return row is not None
