class Task:
    """A task assigned to an employee."""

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
