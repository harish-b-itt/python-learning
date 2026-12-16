a = {10, 20, 30}
b = set()
c = set([10, 20, 30])
d = set((10, 20, 30))

a = {True, "Python", 3.14, 1}
a = {1, "Python", 3.14, True}
print(a)

numbers = {10, 20, 30}

numbers.remove(20)

print(numbers) # Raises error if not found
numbers = {10, 20, 30}

numbers.discard(100)

print(numbers)# Raises error if not found

A = {1, 2, 3, 4}
B = {3, 4, 5, 6}

print(A.union(B)) # "|"
print(A.intersection(B)) # "&"
print(A.difference(B)) # "-"
print(A.symmetric_difference(B)) # "^"

service_a = {101, 102, 103, 104}
service_b = {103, 104, 105, 106}

common_users = service_a & service_b
new_users = service_b - service_a
missing_users = service_a - service_b

print(common_users)
print(new_users)
print(missing_users)

x = frozenset({"apple", "banana", "cherry"})
print(x)
print(type(x))