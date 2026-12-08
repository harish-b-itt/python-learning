try:
    a = 10
    b = 0

    result = a / b
    print(result)

except ZeroDivisionError:
    print("Cannot divide by zero")

print("Program continues...")


# multiple exeption
try:
    number = int(input("Enter a number: "))
    result = 100 / number
    print(result)

except ValueError:
    print("Please enter a valid number")

except ZeroDivisionError:
    print("Number cannot be zero")

# else runs if no error occurs
try:
    number = int("100")
    result = number / 10

except ValueError:
    print("Invalid number")

else: # no error then it'll run
    print("Calculation successful")
    print(result)

# finally
try:
    file = open("sample.txt", "r")
    content = file.read()
    print(content)

except FileNotFoundError:
    print("File does not exist")

finally: # always runs even error is there or not
    print("File operation completed")

#own exeption (raise keyword)
def withdraw(balance, amount):

    if amount > balance:
        raise ValueError("Insufficient balance")

    return balance - amount

print(withdraw(1000, 1500))