file = open(r"C:\Users\harish.b\OneDrive - InTimeTec Visionsoft Pvt. Ltd.,\Documents\Micron - Learning\python-learning\file handling\sample.txt", "r")

# content = file.read()

# print(content)

# file.close()

# file = open("sample.txt", "r")

# print(file.readline())
# print(file.readline()) # one line at a time
lines = file.readlines() # list of lines

print(lines)
file.close()

# autoclose kind of 
with open(r"C:\Users\harish.b\OneDrive - InTimeTec Visionsoft Pvt. Ltd.,\Documents\Micron - Learning\python-learning\file handling\sample.txt", "r") as file:
    content = file.read()
    print(content)

with open("sample_1.txt", "w") as file:
    file.write("Learning Python File Handling")

with open("sample_1.txt", "w") as file:
    file.write("First line\n")
    file.write("Second line\n")
    file.write("Third line")

with open("sample_1.txt", "a") as file:
    file.write("\nFourth line")


# with open("sample.txt", "r+") as file:
    # content = file.read()
    # print(content)

    # file.write("\nNew content")

# with open("sample.txt", "r") as file:

#     print(file.tell())

#     print(file.read(6))

#     print(file.tell())

#     file.seek(10)

#     # file.seek(-6)

#     print(file.read(6))



# sample for binary read and write(Copying)
# with open("photo.jpg", "rb") as source:
#     data = source.read()

# with open("photo_copy.jpg", "wb") as destination:
#     destination.write(data)


import os

print(os.path.exists("sample_1.txt"))

os.rename("sample_1.txt", "new_sample.txt")

os.remove("new_sample.txt")


# JSON file handling
import json

user = {
    "name": "Harish",
    "age": 21,
    "role": "Python Developer"
}

# with open("user.json", "w") as file:
#     json.dump(user, file, indent=2)

#     import json

with open("user.json", "r") as file:
    user = json.load(file)

# print(user["name"])
# print(user["role"])
print(type(user))

import json

# with open("employees.json", "r") as file:
#     data = json.load(file)

# new_employee = {
#     "id": 103,
#     "name": "Kumar",
#     "department": "Data Engineering",
#     "salary": 35000,
#     "skills": ["Python", "SQL"]
# }

# data["employees"].append(new_employee)

# with open("employees.json", "w") as file:
#     json.dump(data, file, indent=4)

import csv

with open("employees.csv", "r", newline="") as file:
    reader = csv.reader(file)

    for row in reader:
        print(row)


    import csv

# with open("employees.csv", "r", newline="") as file:
#     reader = csv.DictReader(file)

#     for employee in reader:
#         print(employee["name"])
#         print(employee["salary"])

import csv

employees = [
    [101, "Harish", "Backend", 30000],
    [102, "Arun", "Testing", 25000],
    [103, "Kumar", "Data Engineering", 35000]
]

with open("new_employees.csv", "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow(["id", "name", "department", "salary"])

    writer.writerows(employees)

import csv

employees = [
    {"id": 101, "name": "Harish", "department": "Backend"},
    {"id": 102, "name": "Rasika", "department": "Testing"}
]

fields = ["id", "name", "department"]

with open("employees.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)

    writer.writeheader()
    writer.writerows(employees)

fields = ['Brand', 'Model']
bikes = [
    {"Brand": "Triumph", "Model" : "Speed 400"},
    {"Brand": "Aprillia", "Model" : "RS457"},
    {"Brand": "Triumph", "Model" : "Scrambler 400"}
]

with open("models.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)

    writer.writeheader()
    writer.writerows(bikes)

with open("models.csv", "r", newline="") as file:
    writer = csv.DictReader(file)

    for b in writer:
        print(b)


import csv

new_employee = {
    "id": 104,
    "name": "Vijay",
    "department": "Backend"
}

with open("employees.csv", "a", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["id", "name", "department"]
    )

    writer.writerow(new_employee)