numbers = (10, 20, 30, 40)

print(numbers)
print(type(numbers))

a = (10, 20, 30)
b = ()
c = tuple()
d = tuple([10, 20, 30])
e = (10, "Python", 3.14, True)

a = (10)
print(type(a))
a = (10,)
print(type(a))
a = 10,
print(type(a))

numbers = (10, 20, 30, 40, 50)

print(numbers[0])    
print(numbers[-1])   
print(numbers[1:4])  
print(numbers[::-1]) 

numbers = (10, 20, 30, 40, 50)

a, *b, c = numbers

print(a)
print(b)
print(c)


employee = ("Harish", 21, "Python Developer")

name, age, role = employee

print(name)
print(age)
print(role)
a = (10)
b = 10,

print(type(a))
print(type(b))