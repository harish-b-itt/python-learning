
import json
import csv
from pathlib import Path
from abc import ABC, abstractmethod
from functools import wraps


# files used by the application
DATA_FILE = "employees.json"
CSV_FILE = "employees.csv"


# a simple decorator to show which operation is running
def log_action(func):
    def wrapper(*args, **kwargs):
        print("\nDoing:", func.__name__)
        return func(*args, **kwargs)
    return wrapper


# profile is created along with an employee(Composition)
class Profile:
    def __init__(self, phone):
        self.phone = phone


# Task can also exist independently of an employee(Aggregation)
class Task:
    statuses = ("Pending", "In Progress", "Completed")
    priorities = {"Low", "Medium", "High"}

    def __init__(self, title, priority="Medium"):
        if priority not in self.priorities:
            raise ValueError("Invalid priority")

        self.title = title
        self.priority = priority
        self.status = "Pending"

    def update_status(self, status):
        if status not in self.statuses:
            raise ValueError("Invalid status")

        self.status = status

    def __str__(self):
        return f"{self.title} - {self.status}"

    def to_dict(self):
        return {
            "title": self.title,
            "priority": self.priority,
            "status": self.status
        }


# common parent class
class Person(ABC):

    @abstractmethod
    def calculate_salary(self):
        pass

    def show_profile(self):
        print("Name:", self.name)


# these two classes share the same parent
class EmployeeInfo(Person):

    def show_profile(self):
        print("Employee ID:", self.emp_id)
        super().show_profile()


class SalaryInfo(Person):

    def show_profile(self):
        print("Salary:", self.calculate_salary())
        super().show_profile()


# Employee inherits from both classes.
# This demonstrates the diamond problem which uses MRO.
class Employee(EmployeeInfo, SalaryInfo):

    company = "ABC Technologies"
    count = 0

    def __init__(self, emp_id, name, salary, phone):
        self.emp_id = emp_id
        self.name = name
        self.__salary = salary

        self.profile = Profile(phone)
        self.tasks = []

        Employee.count += 1

    # property for accessing private salary
    @property
    def salary(self):
        return self.__salary

    @salary.setter
    def salary(self, value):
        if value < 0:
            raise ValueError("Salary cannot be negative")

        self.__salary = value

    def calculate_salary(self):
        return self.salary

    def add_task(self, task):
        self.tasks.append(task)

    def show_tasks(self):
        for task in self.tasks:
            print(task)

    @classmethod
    def change_company(cls, name):
        cls.company = name

    @staticmethod
    def valid_name(name):
        return bool(name.strip())

    def __str__(self):
        return f"{self.emp_id} - {self.name}"

    def __repr__(self):
        return f"Employee({self.emp_id}, {self.name!r})"

    def __eq__(self, other):
        if not isinstance(other, Employee):
            return NotImplemented
        return self.emp_id == other.emp_id

    # adding two employees gives their combined salary
    def __add__(self, other):
        if not isinstance(other, Employee):
            return NotImplemented
        return self.calculate_salary() + other.calculate_salary()

    # number of tasks assigned
    def __len__(self):
        return len(self.tasks)

    def to_dict(self):
        return {
            "emp_id": self.emp_id,
            "name": self.name,
            "salary": self.salary,
            "phone": self.profile.phone,
            "tasks": [task.to_dict() for task in self.tasks],
            "type": self.__class__.__name__
        }


# single inheritance
class FullTimeEmployee(Employee):

    def __init__(self, emp_id, name, salary, phone):
        super().__init__(emp_id, name, salary, phone)

    def calculate_salary(self):
        return self.salary


# single inheritance
class ContractEmployee(Employee):

    def __init__(self, emp_id, name, salary, phone):
        super().__init__(emp_id, name, salary, phone)

    def calculate_salary(self):
        return self.salary * 0.90


# multilevel inheritance
class SeniorEmployee(FullTimeEmployee):

    def calculate_salary(self):
        return self.salary + 5000


# a small file handling class
class EmployeeFile:

    @staticmethod
    def save(employees):
        data = [emp.to_dict() for emp in employees]

        with open(DATA_FILE, "w") as file:
            json.dump(data, file, indent=4)

    @staticmethod
    def load():
        if not Path(DATA_FILE).exists():
            return []

        with open(DATA_FILE, "r") as file:
            data = json.load(file)

        employees = []

        for item in data:
            if item["type"] == "ContractEmployee":
                emp = ContractEmployee(
                    item["emp_id"], item["name"],
                    item["salary"], item["phone"]
                )
            elif item["type"] == "SeniorEmployee":
                emp = SeniorEmployee(
                    item["emp_id"], item["name"],
                    item["salary"], item["phone"]
                )
            else:
                emp = FullTimeEmployee(
                    item["emp_id"], item["name"],
                    item["salary"], item["phone"]
                )

            for task_data in item["tasks"]:
                task = Task(
                    task_data["title"],
                    task_data["priority"]
                )
                task.update_status(task_data["status"])
                emp.add_task(task)

            employees.append(emp)

        return employees

    @staticmethod
    def export_csv(employees):
        with open(CSV_FILE, "w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow(
                ["ID", "Name", "Salary", "Phone", "Tasks"]
            )

            for emp in employees:
                writer.writerow([
                    emp.emp_id,
                    emp.name,
                    emp.calculate_salary(),
                    emp.profile.phone,
                    len(emp)
                ])


# generator to display employees in small batches
def employee_batches(employees, size=2):
    for i in range(0, len(employees), size):
        yield employees[i:i + size]


class EmployeeManager:

    def __init__(self):
        self.employees = EmployeeFile.load()

    @log_action
    def add_employee(self, emp):
        if any(e.emp_id == emp.emp_id for e in self.employees):
            raise ValueError("Employee ID already exists")

        self.employees.append(emp)
        EmployeeFile.save(self.employees)
        print("Employee added")

    def view_employees(self):
        if not self.employees:
            print("No employees found")
            return

        # displaying employees in batches
        for batch in employee_batches(self.employees):
            for emp in batch:
                print(emp, "-", emp.calculate_salary())

    def search_employee(self, name):
        result = list(filter(
            lambda emp: name.lower() in emp.name.lower(),
            self.employees
        ))

        for emp in result:
            print(emp)

        if not result:
            print("Employee not found")

    @log_action
    def update_salary(self, emp_id, salary):
        emp = self.get_employee(emp_id)
        emp.salary = salary
        EmployeeFile.save(self.employees)
        print("Salary updated")

    def get_employee(self, emp_id):
        for emp in self.employees:
            if emp.emp_id == emp_id:
                return emp

        raise ValueError("Employee not found")

    @log_action
    def assign_task(self, emp_id, title, priority):
        emp = self.get_employee(emp_id)
        task = Task(title, priority)
        emp.add_task(task)

        EmployeeFile.save(self.employees)
        print("Task assigned")

    def update_task(self, emp_id, task_number, status):
        emp = self.get_employee(emp_id)

        if task_number < 1 or task_number > len(emp.tasks):
            raise ValueError("Invalid task number")

        emp.tasks[task_number - 1].update_status(status)

        EmployeeFile.save(self.employees)
        print("Task updated")

    def show_report(self, *employees, **options):
        selected = list(employees) if employees else self.employees

        if options.get("sort_by_salary"):
            selected = sorted(
                selected,
                key=lambda emp: emp.calculate_salary()
            )

        for emp in selected:
            emp.show_profile()
            print("Phone:", emp.profile.phone)
            emp.show_tasks()
            print("----------------")

    def export_report(self):
        EmployeeFile.export_csv(self.employees)
        print("CSV report created")

    def save(self):
        EmployeeFile.save(self.employees)


def main():

    manager = EmployeeManager()

    while True:
        print("\n--- Employee Management ---")
        print("1. Add employee")
        print("2. View employees")
        print("3. Search employee")
        print("4. Update salary")
        print("5. Assign task")
        print("6. Update task")
        print("7. Employee report")
        print("8. Export CSV")
        print("9. Change company name")
        print("0. Exit")

        choice = input("Enter choice: ")

        try:

            if choice == "1":
                emp_id = input("Employee ID: ")
                name = input("Name: ")

                if not Employee.valid_name(name):
                    raise ValueError("Name cannot be empty")

                salary = float(input("Salary: "))
                phone = input("Phone: ")

                print("1. Full time")
                print("2. Contract")
                print("3. Senior")

                emp_type = input("Employee type: ")

                if emp_type == "2":
                    emp = ContractEmployee(
                        emp_id, name, salary, phone
                    )
                elif emp_type == "3":
                    emp = SeniorEmployee(
                        emp_id, name, salary, phone
                    )
                else:
                    emp = FullTimeEmployee(
                        emp_id, name, salary, phone
                    )

                manager.add_employee(emp)

            elif choice == "2":
                manager.view_employees()

            elif choice == "3":
                name = input("Enter employee name: ")
                manager.search_employee(name)

            elif choice == "4":
                emp_id = input("Employee ID: ")
                salary = float(input("New salary: "))
                manager.update_salary(emp_id, salary)

            elif choice == "5":
                emp_id = input("Employee ID: ")
                title = input("Task title: ")
                priority = input("Priority (Low/Medium/High): ")
                manager.assign_task(emp_id, title, priority)

            elif choice == "6":
                emp_id = input("Employee ID: ")
                emp = manager.get_employee(emp_id)

                emp.show_tasks()

                number = int(input("Task number: "))
                status = input(
                    "Status (Pending/In Progress/Completed): "
                )

                manager.update_task(emp_id, number, status)

            elif choice == "7":
                manager.show_report(
                    sort_by_salary=True
                )

            elif choice == "8":
                manager.export_report()

            elif choice == "9":
                name = input("New company name: ")
                Employee.change_company(name)
                print("Company name changed")

            elif choice == "0":
                manager.save()
                print("Data saved. Goodbye!")
                break

            else:
                print("Invalid choice")

        except (ValueError, TypeError) as error:
            print("Error:", error)

        except (OSError, json.JSONDecodeError) as error:
            print("File error:", error)


if __name__ == "__main__":
    main()
