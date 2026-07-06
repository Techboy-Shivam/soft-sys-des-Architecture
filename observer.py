from abc import ABC, abstractmethod

# ============================================================================
# Task 2.3d — Observer Pattern Implementation
# ============================================================================

class MarksObserver(ABC):
    """Abstract Observer Interface."""
    @abstractmethod
    def update(self, student_id: int, new_marks: float) -> None:
        pass


class MarksUpdateNotifier:
    """Subject (Observable) tracking records configuration updates."""
    def __init__(self):
        self._observers = []

    def register_observer(self, observer: MarksObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def deregister_observer(self, observer: MarksObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify_observers(self, student_id: int, new_marks: float) -> None:
        for observer in self._observers:
            observer.update(student_id, new_marks)


class EmailNotifier(MarksObserver):
    """Concrete Observer 1: Email Alert Operations Handling."""
    def update(self, student_id: int, new_marks: float) -> None:
        print(f"[Email Service Alert] Dispatching automated notification to Student ID: {student_id}. Grades updated to: {new_marks}%")


class AuditLogNotifier(MarksObserver):
    """Concrete Observer 2: Security System Logging Registry Actions."""
    def update(self, student_id: int, new_marks: float) -> None:
        print(f"[Audit Log System] SECURITY EVENT: Student ID {student_id} performance metric adjusted to {new_marks}%. Transaction logged securely.")


# Execution block demonstrating decoupling mechanics
if __name__ == "__main__":
    print("--- Initializing Loosely Coupled Marks Notification Pipeline ---")
    
    # Initialize Subject
    notifier = MarksUpdateNotifier()
    
    # Initialize Observers
    email_service = EmailNotifier()
    audit_service = AuditLogNotifier()
    
    # Register subscribers
    notifier.register_observer(email_service)
    notifier.register_observer(audit_service)
    
    # Simulate a grading transaction inside the admin panel
    print("\n[Admin Action] Updating student grades...")
    notifier.notify_observers(student_id=99402, new_marks=94.5)
    
    # Demonstrate clean runtime decoupling / deregistering capabilities
    print("\n[System Maintenance] Disabling Email Service temporarily...")
    notifier.deregister_observer(email_service)
    
    print("\n[Admin Action] Updating another student's grades...")
    notifier.notify_observers(student_id=77201, new_marks=88.0)