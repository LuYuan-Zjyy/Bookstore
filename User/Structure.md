books: 
{
  "_id": ObjectId,                    // MongoDB 自动生成的ID
  "id": String,                       // 图书唯一标识（来自SQLite）
  "title": String,                    // 书名
  "author": String,                   // 作者
  "publisher": String,                // 出版社
  "original_title": String,           // 原作名
  "translator": String,               // 译者
  "pub_year": String,                 // 出版年
  "pages": Number,                    // 页数
  "price": Number,                    // 价格
  "currency_unit": String,            // 货币单位
  "binding": String,                  // 装帧
  "isbn": String,                     // ISBN
  "author_intro": String,             // 作者简介
  "book_intro": String,               // 图书简介
  "content": String,                  // 目录内容
  "tags": String,                     // 标签
  "picture": Binary,                  // 封面图片（BLOB）
  "migrated_at": Date                 // 迁移时间戳
}

users
{
  "_id": ObjectId,
  "user_id": String,                  // 用户ID（唯一）
  "password": String,                 // 密码
  "balance": Number,                  // 余额
  "token": String,                     // 认证令牌
  "terminal": String                  // 终端标识
}

user_stores
{
  "_id": ObjectId,
  "user_id": String,                  // 用户ID
  "store_id": String                  // 商店ID
}

store_books
{
  "_id": ObjectId,
  "store_id": String,                 // 商店ID
  "book_id": String,                  // 图书ID
  "book_info": String,                // 图书信息（JSON字符串）
  "stock_level": Number               // 库存数量
}

orders
{
  "_id": ObjectId,
  "order_id": String,                  // 订单ID（唯一）
  "user_id": String,                  // 用户ID
  "store_id": String                  // 商店ID
}

order_details
{
  "_id": ObjectId,
  "order_id": String,                  // 订单ID
  "book_id": String,                   // 图书ID
  "count": Number,                     // 数量
  "price": Number                      // 价格
}