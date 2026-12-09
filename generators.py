def get_numbers():
    yield 1
    yield 2
    yield 3
    yield 4
    yield 5

result = get_numbers()

print(next(result))

def demo():
    print("Step 1")
    yield 10

    print("Step 2")
    yield 20

    print("Step 3")
    yield 30

gen = demo() # Creates the generator object

print(next(gen)) # Executes until yield 10. Returns 10 and pauses.
print(next(gen)) 
print(next(gen))

numbers = [x for x in range(1000000)] # normal List 
numbers = (x for x in range(1000000)) # generator obj

# pass params in the generator 
def calculate():
    number = yield "Ready"

    while True:
        number = yield number * 2

gen = calculate()

print(next(gen))
print(gen.send(10))
print(gen.send(20))
print(gen.send(30))


def first():
    yield 1
    yield 2

def second():
    yield 3
    yield 4

def combined():
    yield from first()
    yield from second()

print(list(combined()))



def gen():
    yield 1
    print("Ready")

call = gen()
print(next(call))
# print(next(call))