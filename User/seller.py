from base_user import BaseUser

class Seller(BaseUser):
    def __init__(self, user_id, password):
        super().__init__(user_id, password, "seller")
    
    def create_store(self, store_name):
        """卖家创建店铺"""
        print(f"卖家 {self.user_id} 创建店铺: {store_name}")
        return True
