class Employee:
    pass

emp1 = Employee()

emp1.name = "Harish"
emp1.age = 21
emp1.salary = 30000

print(emp1.name)
print(emp1.age)
print(emp1.salary)


class Employee:
    pass

emp1 = Employee()
emp2 = emp1
emp3 = Employee()

emp1.name = "Harish"

print(emp2.name)
print(emp1 is emp2)
print(emp1 is emp3)