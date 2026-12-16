from .person import EmployeeInfo, SalaryInfo
from .profile import Profile


class Employee(EmployeeInfo, SalaryInfo):
    """Base employee with shared details and common operations."""

    company = "ABC Technologies"
    count = 0

    def __init__(self, emp_id, name, salary, phone):
        self.emp_id = emp_id
        self.name = name
        # Use the property so the salary validation also runs at creation.
        self.salary = salary
        self.profile = Profile(phone)
        self.tasks = []
        Employee.count += 1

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

    def __add__(self, other):
        if not isinstance(other, Employee):
            return NotImplemented
        return self.calculate_salary() + other.calculate_salary()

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


class FullTimeEmployee(Employee):
    pass


class ContractEmployee(Employee):
    def calculate_salary(self):
        return self.salary * 0.90


class SeniorEmployee(FullTimeEmployee):
    def calculate_salary(self):
        return self.salary + 5000
