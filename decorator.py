def my_decorator(func):

    def wrapper(*args, **kwargs):

        print("Before execution")

        result = func(*args, **kwargs)

        print("After execution")

        return result

    return wrapper


@my_decorator # before function call the decorator will be called then the main func executes.(Decorating)
def add(a, b):
    return a + b


print(add(10, 20))


# multiple decorator
def decorator1(func):
    def wrapper():
        print("Decorator 1 - Before")
        func()
        print("Decorator 1 - After")
    return wrapper


def decorator2(func):
    def wrapper():
        print("Decorator 2 - Before")
        func()
        print("Decorator 2 - After")
    return wrapper

# D1 -> func(which have one more decor that will execute) -> D2 -> func(hello) -> D2(return) -> D1(return) -> end 
@decorator1
@decorator2
def greet():
    print("Hello")

greet()

# with args
def check_login(func):
    # receives the args sent in the og func
    def wrapper(username):
        print("Checking user authentication...")

        if username == "Harish":
            print("Login successful!")
            return func(username)
        else:
            print("Access denied!")

    return wrapper


@check_login
def dashboard(username):
    print(f"Welcome to your dashboard, {username}!")


dashboard("Harish") # dashboard = check_logic(dashboard)
dashboard("John")