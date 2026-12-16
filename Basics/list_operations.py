a = []
b = list()
c = [10, 20, 30]
d = list((10, 20, 30))
numbers = [10, 20, 30, 40, 50]

print(numbers[0])   
print(numbers[-1])  
print(numbers[1:4]) 
print(numbers[::-1]) 

numbers = [10, 20, 30]

numbers.extend([40])

print(numbers)


a = [1, 2]
a.extend((3, 4))
a.extend("AB")

print(a)
