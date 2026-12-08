print(10 == 10)
print(10 > 10)
print(9 > 10)
print(10 < 9)
print(10 >= 10)
print("11" == "11")

print(bool(1))
print(bool("1"))
print(bool(""))
print(bool(0))
print(bool([]))
print(bool({}))
print(bool([1,2]))
print(bool([0]))

class myclass():
  def __len__(self):
    return 0

myobj = myclass()
print(bool(myobj))

number = "27"
print(isinstance(number, int))