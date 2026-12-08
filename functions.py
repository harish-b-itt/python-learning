def calculate():
    result = 10 + 20
    print(result)

value = calculate()
print(value)


def calculate():
    return 10 + 20

value = calculate()
print(value)

def introduce(name, city, age):
    print(name, age, city)

introduce(name="Harish", age=21, city="Bangalore")

# error positional before keyword args
def employee(name, age, salary):
    print(name, age, salary)

# employee(name="Harish", 21, 30000)


# default param
def func(name, message="Alright!"):
    print(message, name)

func("Harish")
func("Harish", "Not Good")

# Before / only positional args
def calculate(a, b, /):
    return a + b

print(calculate(10, 20))

# After * only Keyword args
def create_user(name, *, role, active):
    print(name, role, active)

create_user("Harish", role="Admin", active=True)

def example(a, b, /, c, *, d, e):
    print(a, b, c, d, e)

example(10, 20, 30, d=40, e=50) 


# Python evaluates default argument expressions when the function is defined, not every time it is called.
def add_item(item, items=[]):
    items.append(item)
    return items

print(add_item("Speed 400"))
print(add_item("T4"))
print(add_item("Scrambler 400"))
print(add_item("Dayatona 675"))

def add_numbers(*args):
    print(args)

add_numbers(10, 20)
add_numbers(10, 20, 30)
add_numbers(10, 20, 30, 40, 50)

def calculate(*args):
    print(type(args))
    print(args)

calculate(10, 20, 30, 40)

def calculate(*numbers):
    print(numbers)

calculate(10, 20, 30)

# positional args
def total(*args):
    result = 0

    for num in args:
        result += num

    return result

print(total(10, 20, 30, 40))

def show_values(*args):
    print("First:", args[0])
    print("Last:", args[-1])

show_values(10, 20, 30, 40)


#Keyword args
def create_user(**kwargs):
    print(kwargs)

create_user(name="Harish", age=21, city="Bangalore")

def employee_details(**kwargs):
    print(type(kwargs))
    print(kwargs)

employee_details(
    name="Harish",
    role="Python Developer",
    experience=1
)


def employee_details(**kwargs):
    print("Name:", kwargs["name"])
    print("Role:", kwargs["role"])
    print("Experience:", kwargs["experience"])

employee_details(
    name="Harish",
    role="Backend Developer",
    experience=1
)


def student_details(*args, **kwargs):
    print("Positional:", args)
    print("Keyword:", kwargs)

student_details(
    "Harish",
    21,
    "AI & DS",
    city="Bangalore",
    company="Micron"
)

# Local scope
def calculate():
    price = 1000
    discount = 100

    total = price - discount

    print(total)

calculate()

# Enclosing Scope
def outer():
    message = "Hello from outer"

    def inner():
        print(message)

    inner()

outer()

# Global scope
company = "Micron"

def employee():
    print(company)

employee()
count = 10

def update():
    global count
    count = 20

update()

print(count)

# LEGB Rule
x = "Global"

def outer():

    x = "Enclosing"

    def inner():

        x = "Local"

        print(x)

    inner()

outer()

# make local as enclosed scope
def outer():
    x = 10

    def inner():
        nonlocal x
        x = 20

    inner()

    print(x)

outer()

### Lambda Functions

check_age = lambda age: "Adult" if age >= 18 else "Minor"

print(check_age(21))
print(check_age(15))

numbers = [10, 15, 20, 25, 30, 35]

result = filter(lambda n: n > 15, numbers)

print(list(result))

numbers = [10, 15, 20, 25, 30, 35]

result = map(lambda x : x * 10, numbers)
print(list(result))


users = [
    {"name": "Harish", "age": 21},
    {"name": "Arun", "age": 25},
    {"name": "Kumar", "age": 19}
]

result = sorted(users, key = lambda x : x["age"])

print(result)