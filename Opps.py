class Atm:
    def __init__(self):
        self.bal = 0
        self.pin = ""
        self.menu()

    def menu(self):
        user_input = input("""
How would you like to proceed?
    
    Enter 1 to create pin 
    Enter 2 to deposit
    Enter 3 to withdraw
    Enter 4 to check balance 
    Enter 5 to exit 

Choice: """)
    
        if user_input == "1":
            self.create_pin()
        elif user_input == "2":
            self.deposite()
        elif user_input == "3":
            self.withdraw()
        elif user_input == "4":
            self.check_bal()
        else:
            print("Exit")

    def check_pin(self):
        temp = input("enter pin: ")
        if temp == self.pin:
            print("correct pin")
            return True
        print("incorrect pin")
        return False

    def create_pin(self):
        self.pin = input("input your pin: ") 
        print("pin set")

    def deposite(self):
        if self.check_pin():
            temp = input("enter amount to deposit: ")
            try:
                amount = float(temp)
                self.bal = self.bal + amount
                print("deposit updated")
            except ValueError:
                print("Please enter a valid number")

    def withdraw(self):
        if self.check_pin():
            temp = input("enter amount to withdraw: ")
            try:
                amount = float(temp)
                if amount <= self.bal:
                    self.bal = self.bal - amount
                    print("withdrawal successful, balance updated")
                else:
                    print("insufficient balance")
            except ValueError:
                print("Please enter a valid number")

    def check_bal(self):
        if self.check_pin():
            print("total balance:", self.bal)

# Create an ATM instance to start the program
if __name__ == "__main__":
    atm = Atm()
    atm.menu()