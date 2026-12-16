import json

from .models.employee import (
    ContractEmployee,
    Employee,
    FullTimeEmployee,
    SeniorEmployee,
)
from .services.employee_service import EmployeeService


def main():
    manager = EmployeeService()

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

                employee_classes = {
                    "1": FullTimeEmployee,
                    "2": ContractEmployee,
                    "3": SeniorEmployee,
                }
                employee_class = employee_classes.get(emp_type, FullTimeEmployee)
                employee = employee_class(emp_id, name, salary, phone)
                manager.add_employee(employee)

            elif choice == "2":
                manager.view_employees()

            elif choice == "3":
                manager.search_employee(input("Enter employee name: "))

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
                employee = manager.get_employee(emp_id)
                employee.show_tasks()
                task_number = int(input("Task number: "))
                status = input("Status (Pending/In Progress/Completed): ")
                manager.update_task(emp_id, task_number, status)

            elif choice == "7":
                manager.show_report(sort_by_salary=True)

            elif choice == "8":
                manager.export_report()

            elif choice == "9":
                Employee.change_company(input("New company name: "))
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
