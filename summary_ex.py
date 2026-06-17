from abc import ABC, abstractmethod

class BaseAccount(ABC):
    bank_name = "Vietcombank"
    def __init__(self, account_number, account_name):
        self.account_number = account_number
        self.account_name = account_name
        self.__balance = 0

    @property
    def balance(self):
        return self.__balance

    @property
    def account_name(self):
        return self.__account_name

    @account_name.setter
    def account_name(self, value):
        self.__account_name = " ".join(value.strip().upper().split())

    def _set_balance(self, amount):
        self.__balance = amount

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

class SavingsAccount(BaseAccount):
    def __init__(self, account_number, account_name, interest_rate):
        super().__init__(account_number, account_name)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        fee = amount * 0.02
        total = amount + fee

        if total > self.balance:
            print("So du khong du!")
            return False

        self._set_balance(self.balance - total)

        print("Rut tien thanh cong!")
        print(f"So tien rut: {amount} VND")
        print(f"Phi rut truoc han: {fee} VND")
        print(f"So du con lai: {self.balance} VND")
        return True

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)

        print(f"Tien lai nhan duoc: +{interest:,.0f} VND")
        print(f"So du moi: {self.balance:,.0f} VND")


class CreditAccount(BaseAccount):
    def __init__(self, account_number, account_name, credit_limit):
        super().__init__(account_number, account_name)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        if self.balance - amount < -self.credit_limit:
            print("Vuot qua han muc thau chi cho phep!")
            return False
        self._set_balance(self.balance - amount)
        print("Rut tien thanh cong!")
        print(f"So du hien tai: {self.balance} VND")
        return True

class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5_000_000:
            cashback = amount * 0.01
            self._set_balance(self.balance + cashback)
            print(f"[Premium] Hoan tien: {cashback} VND")

class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    pass

class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[VNPay] Dang ket noi tai khoan {account.account_number}")
        account.withdraw(amount)

class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Viettel Money] Dang ket noi tai khoan {account.account_number}")
        account.withdraw(amount)

def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)
        print(f"Thanh toan thanh cong {amount} VND")
    except AttributeError:
        print("Cong thanh toan khong hop le hoac chua duoc tich hop")

def input_float(message):
    while True:
        try:
            value = float(input(message).replace(",", ""))
            if value <= 0:
                print("Phai lon hon 0")
                continue
            return value
        except ValueError:
            print("Du lieu khong hop le")

accounts = []
current_account = None

def create_account():
    global current_account
    print("""
1. Savings Account
2. Credit Account
3. Hybrid Account
            """)

    choice = input("Chon loai tai khoan: ")
    account_number = input("Nhap so tai khoan 10 chu so: ")
    if not BaseAccount.validate_account_number(account_number):
        print("So tai khoan khong hop le!")
        return
    account_name = input("Nhap ten chu tai khoan: ")
    match choice:
        case "1":
            rate = float(input("Nhap lai suat: "))
            acc = SavingsAccount(account_number, account_name, rate)

        case "2":
            limit = input_float("Nhap han muc tin dung: ")
            acc = CreditAccount(account_number, account_name, limit)

        case "3":
            rate = float(input("Nhap lai suat: "))
            acc = HybridAccount(account_number, account_name, rate)

        case _:
            print("Lua chon khong hop le")
            return

    accounts.append(acc)
    current_account = acc
    print("Mo tai khoan thanh cong!")
    print(f"Chu tai khoan: {acc.account_name}")

def show_info():
    if current_account is None:
        print("Chua co tai khoan!")
        return
    print("===== THONG TIN =====")
    print(f"Loai: {type(current_account).__name__}")
    print(f"Ngan hang: {current_account.bank_name}")
    print(f"So TK: {current_account.account_number}")
    print(f"Chu TK: {current_account.account_name}")
    print(f"So du: {current_account.balance}")
    print("MRO:")
    for cls in type(current_account).mro():
        print(cls.__name__)

def transaction():
    if current_account is None:
        print("Chua co tai khoan!")
        return
    print("""
1. Nap tien
2. Rut tien
""")
    choice = input("Nhap lua chon cua ban: ")
    amount = input_float("Nhap so tien: ")
    if choice == "1":
        current_account.deposit(amount)
        if isinstance(current_account, HybridAccount):
            current_account.cashback_reward(amount)
        print(f"So du moi: {current_account.balance}")

    elif choice == "2":
        current_account.withdraw(amount)

def apply_interest():
    if isinstance(current_account, (SavingsAccount, HybridAccount)):
        current_account.apply_interest()
    else:
        print("Tai khoan nay khong ho tro tinh lai")

def overloading_demo():
    if len(accounts) < 2:
        print("Can it nhat 2 tai khoan")
        return
    print("Danh sach tai khoan:")
    for i, acc in enumerate(accounts):
        print(f"{i}. {acc.account_name}")
    index = int(input("Chon tai khoan doi ung: "))
    other = accounts[index]
    if current_account < other:
        print("Tai khoan hien tai nho hon")
    else:
        print("Tai khoan hien tai lon hon hoac bang")
    print(f"Tong tai san: {current_account + other} VND")

def payment():
    if current_account is None:
        print("Chua co tai khoan!")
        return
    print("""
1. VNPay
2. Viettel Money
""")
    choice = input("Chon cong: ")
    amount = input_float("Nhap so tien hoa don: ")
    gateway = None
    if choice == "1":
        gateway = VNPayGateway()
    elif choice == "2":
        gateway = ViettelMoneyGateway()
    process_payment(gateway,current_account,amount)

def main():
    while True:
        choice = input("""
===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====
1. Mở tài khoản mới (Chọn loại tài khoản)
2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)
3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)
4. Tích lũy / Áp dụng lãi suất định kỳ
5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)
6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)
7. Thoát chương trình
==============================================
Chọn chức năng (1-7): """)
        if not choice.isdigit():
            print("Lua chon chua hop le!")
            continue
        choice = int(choice)

        match choice:
            case 1:
                create_account()

            case 2:
                show_info()

            case 3:
                transaction()

            case 4:
                apply_interest()

            case 5:
                overloading_demo()

            case 6:
                payment()

            case 7:
                print("Thoat chuong trinh !")
                break

            case _:
                print("Lua chon khong hop le")
                
if __name__ == "__main__":
    main()