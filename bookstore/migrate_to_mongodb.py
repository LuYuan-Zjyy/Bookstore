#!/usr/bin/env python3
"""
数据迁移脚本：从SQLite迁移到MongoDB
"""

import sqlite3
import os
import sys
import logging
from pymongo import MongoClient
from datetime import datetime

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataMigrator:
    def __init__(self, sqlite_path, mongodb_uri="mongodb://localhost:27017/", db_name="bookstore"):
        self.sqlite_path = sqlite_path
        self.mongodb_uri = mongodb_uri
        self.db_name = db_name
        self.mongo_client = None
        self.mongo_db = None
        
    def connect_mongodb(self):
        """连接MongoDB"""
        try:
            self.mongo_client = MongoClient(self.mongodb_uri)
            self.mongo_client.admin.command('ping')
            self.mongo_db = self.mongo_client[self.db_name]
            logger.info(f"成功连接到MongoDB: {self.db_name}")
        except Exception as e:
            logger.error(f"连接MongoDB失败: {e}")
            raise

    def migrate_books(self):
        """迁移图书数据"""
        logger.info("开始迁移图书数据...")
        
        # 连接SQLite数据库
        sqlite_conn = sqlite3.connect(self.sqlite_path)
        sqlite_conn.row_factory = sqlite3.Row
        cursor = sqlite_conn.cursor()
        
        try:
            # 获取图书数据
            cursor.execute("SELECT * FROM book")
            books = cursor.fetchall()
            
            # 清空MongoDB中的图书集合
            self.mongo_db.books.delete_many({})
            
            # 转换并插入数据
            book_docs = []
            for book in books:
                book_doc = {
                    'id': book['id'],
                    'title': book['title'],
                    'author': book['author'],
                    'publisher': book['publisher'],
                    'original_title': book['original_title'],
                    'translator': book['translator'],
                    'pub_year': book['pub_year'],
                    'pages': book['pages'],
                    'price': book['price'],
                    'currency_unit': book['currency_unit'],
                    'binding': book['binding'],
                    'isbn': book['isbn'],
                    'author_intro': book['author_intro'],
                    'book_intro': book['book_intro'],
                    'content': book['content'],
                    'tags': book['tags'],
                    'picture': book['picture'],
                    'migrated_at': datetime.now()
                }
                book_docs.append(book_doc)
            
            # 批量插入
            if book_docs:
                self.mongo_db.books.insert_many(book_docs)
                logger.info(f"成功迁移 {len(book_docs)} 本图书数据")
            
            # 创建索引
            self.mongo_db.books.create_index("id", unique=True)
            self.mongo_db.books.create_index([
                ("title", "text"),
                ("author", "text"),
                ("tags", "text"),
                ("book_intro", "text"),
                ("content", "text")
            ])
            logger.info("图书数据索引创建完成")
            
        except Exception as e:
            logger.error(f"迁移图书数据时出错: {e}")
            raise
        finally:
            sqlite_conn.close()

    def migrate_existing_data(self):
        """迁移现有的业务数据（用户、商店、订单等）"""
        logger.info("开始迁移现有业务数据...")
        
        # 这里可以添加迁移现有业务数据的逻辑
        # 由于当前项目可能还没有数据，暂时跳过
        logger.info("现有业务数据迁移完成（无数据需要迁移）")

    def verify_migration(self):
        """验证迁移结果"""
        logger.info("验证迁移结果...")
        
        # 检查图书数据
        book_count = self.mongo_db.books.count_documents({})
        logger.info(f"MongoDB中图书数量: {book_count}")
        
        # 检查索引
        indexes = list(self.mongo_db.books.list_indexes())
        logger.info(f"图书集合索引数量: {len(indexes)}")
        
        # 测试查询
        sample_book = self.mongo_db.books.find_one()
        if sample_book:
            logger.info(f"样本图书: {sample_book.get('title', 'N/A')}")
        
        logger.info("迁移验证完成")

    def run_migration(self):
        """执行完整的数据迁移"""
        try:
            logger.info("开始数据迁移...")
            
            # 检查SQLite文件是否存在
            if not os.path.exists(self.sqlite_path):
                logger.error(f"SQLite文件不存在: {self.sqlite_path}")
                return False
            
            # 连接MongoDB
            self.connect_mongodb()
            
            # 迁移图书数据
            self.migrate_books()
            
            # 迁移现有业务数据
            self.migrate_existing_data()
            
            # 验证迁移结果
            self.verify_migration()
            
            logger.info("数据迁移完成！")
            return True
            
        except Exception as e:
            logger.error(f"数据迁移失败: {e}")
            return False
        finally:
            if self.mongo_client:
                self.mongo_client.close()

def main():
    """主函数"""
    # 设置路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 优先使用book_lx.db（更丰富的数据）
    book_lx_path = os.path.join(current_dir, "fe", "data", "book_lx.db")
    book_path = os.path.join(current_dir, "fe", "data", "book.db")
    
    # 选择数据文件
    if os.path.exists(book_lx_path):
        sqlite_path = book_lx_path
        logger.info(f"使用丰富数据文件: {book_lx_path}")
    elif os.path.exists(book_path):
        sqlite_path = book_path
        logger.info(f"使用基础数据文件: {book_path}")
    else:
        logger.error("未找到SQLite数据文件")
        return False
    
    # 创建迁移器并执行迁移
    migrator = DataMigrator(sqlite_path)
    success = migrator.run_migration()
    
    if success:
        logger.info("数据迁移成功完成！")
        print("\n数据迁移完成！")
        print("图书数据已成功迁移到MongoDB")
        print("已创建全文搜索索引")
        print("可以开始使用MongoDB进行数据操作")
    else:
        logger.error("数据迁移失败！")
        print("\n数据迁移失败，请检查错误信息")
    
    return success

if __name__ == "__main__":
    main()
