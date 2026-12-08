a = 10
b = 10

print(a == b)
print(a is b)
print(id(a))
print(id(b))

#stires and cache's certain numbers -5 to 256
a = 10000000000000000
b = 10000000000000000

print(a == b)
print(a is b)
print(id(a))
print(id(b))

a = [10, 20, 30]
b = [10, 20, 30]

# Compares values
print(a == b)

# Compares address
print(a is b)