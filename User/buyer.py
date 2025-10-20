from base_user import BaseUser

class Buyer(BaseUser):
    def __init__(self, user_id, password):
        super().__init__(user_id, password, "buyer")
    
    def recharge(self, amount):
        """买家充值"""
        print(f"买家 {self.user_id} 充值 {amount} 元")
        return True
