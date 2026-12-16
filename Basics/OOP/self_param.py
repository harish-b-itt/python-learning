class Employee: # Does have default __init__() it will be overwritten if you define your own 
    def __init__(self, name, age):
        self.name = name
        self.age = age
    def simple(self):
        print("ooo")

emp1 = Employee("Harish", 22)
emp2 = Employee("Arun", 25)

print(emp1.__dict__)
print(emp2.__dict__)
# self refers to the current obj to assign. 
# __new__() which actually created the obj so this the actual constructor the __init__() one is for initialize.
class Test:
    value = 10

    @classmethod
    def update(cls):
        cls.value = 20

    @staticmethod
    def show():
        print(Test.value)

Test.update()
Test.show()


class Employee:
    company = "Micron"

    @classmethod
    def change(cls):
        cls.company = "Google"

    @staticmethod
    def show():
        print(Employee.company)

emp1 = Employee()
emp1.company = "Amazon"

Employee.change()

print(emp1.company)
print(Employee.company)