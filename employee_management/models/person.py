from abc import ABC, abstractmethod


class Person(ABC):
    """Common parent class for people in the system."""

    @abstractmethod
    def calculate_salary(self):
        pass

    def show_profile(self):
        print("Name:", self.name)


class EmployeeInfo(Person):
    def show_profile(self):
        print("Employee ID:", self.emp_id)
        super().show_profile()


class SalaryInfo(Person):
    def show_profile(self):
        print("Salary:", self.calculate_salary())
        super().show_profile()
