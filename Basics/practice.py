day = 8
match day:
    case 1:
        print("Monday")
    case 2:
        print("Tuesday")
    case 3:
        print("Wednesday")
    case 4:
        print("Thursday")
    case 5:
        print("Friday")
    case 6:
        print("Saturday")
    case 7:
        print("Sunday")
    case _:
        print("Looking forward to the Weekend")


condition = lambda age : "Allowed" if age > 18 else "Not Allowed"

print(condition(10))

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


# t = [1, 2, 3]
# t1 = [4, 5, 6]

# t.append(t1)
# print(t) 

# t = [1, 2, 3]
# t1 = [4, 5, 6]
# t3 = "ABC"
# t.extend(t1)
# t.extend(t3)
# t.append(t3)
# print(t) 

t1 = (1, )
print(type(t1))

x = 10

def outer():
    global x
    def inner():
        print(x)
    return inner()

