student = {
    "name": "Harish",
    "age": 22,
    "marks": 85
}

student = dict(name="Harish", age=22, marks=85)

student = {}

# or
student = dict()

student = dict([
    ("name", "Harish"),
    ("age", 22),
    ("marks", 85)
])

student = {
    "name": "Harish",
    "age": 22,
    "marks": 85
}

print(student["name"])
print(student["age"])

print(student.get("name"))
print(student.get("salary"))

student = {
    "name": "Harish",
    "age": 22
}

student["city"] = "Bangalore"

print(student)

student = {
    "name": "Harish",
    "age": 22
}

student.update({
    "age": 23,
    "city": "Bangalore",
    "role": "Developer"
})

print(student)

keys = ["A", "B", "C"]

data = dict.fromkeys(keys, [])

data["A"].append(10)

print(data)

marks = {
    "Maths": 90,
    "Science": 85,
    "English": 95
}

print(len(marks))
print(sorted(marks))
print(max(marks.values()))
print(sum(marks.values()))

models = [
    "speed 400",
    "T4",
    "speed 400",
    "Scrambler 400",
    "T4",
    "speed 400"
]

counts = {}

for role in models:
    counts[role] = counts.get(role, 0) + 1

print(counts)

numbers = [1, 2, 3, 2, 1, 4, 2, 5, 1]

freq = {}

for num in numbers:
    if num not in freq:
        freq[num] = 1
    else:
        freq[num] += 1

print(freq)


employees = {
    "Harish": 30000,
    "Arun": 45000,
    "Kumar": 35000,
    "Ravi": 50000
}

max = 0
max_name = ""
for name, salary in employees.items():
    if max < salary:
        max = salary
        max_name = name
    
print(max_name + " :", employees[max_name])

employees = [
    {"name": "Harish", "department": "Backend"},
    {"name": "Arun", "department": "Testing"},
    {"name": "Kumar", "department": "Backend"},
    {"name": "Ravi", "department": "Testing"},
    {"name": "John", "department": "Frontend"}
]

name_list = {}

for rec in employees:
    dept = rec["department"]
    name = rec["name"]
    if dept not in name_list:
        name_list[dept] = []
        name_list[dept].append(name)
    else:
        name_list[dept].append(name)
print(name_list)