from abc import ABC, abstractmethod
from typing import List

# ============================================================================
# Task 2.3b — Dependency Inversion Principle Implementation
# ============================================================================

class EnrollmentRepository(ABC):
    """
    Interface for Enrollment data persistence operations.
    Satisfies the Dependency Inversion Principle (DIP) by ensuring high-level 
    business logic modules depend on this abstraction rather than concrete db implementations.
    """
    @abstractmethod
    def save(self, enrollment) -> bool:
        pass

    @abstractmethod
    def find_by_student_id(self, student_id: int) -> List[object]:
        pass


# ============================================================================
# Task 2.3a — Core Domain Classes applying SOLID principles
# ============================================================================

class Student:
    """
    Applies the Single Responsibility Principle (SRP).
    This class manages only core student profile identities. It contains NO 
    methods for sending emails or notifications, isolating notification changes from student entities.
    """
    def __init__(self, student_id: int, name: str, department: str):
        self.student_id: int = student_id
        self.name: str = name
        self.department: str = department

    def get_profile_details(self) -> dict:
        return {
            "id": self.student_id,
            "name": self.name,
            "department": self.department
        }


class Enrollment:
    """
    Applies the Open/Closed Principle (OCP).
    The base enrollment logic is open for extension (via subclassing) but closed for modification.
    New types of behaviors (like waitlisting) are introduced by creating subclasses without altering this file.
    """
    def __init__(self, student_id: int, course_code: str, base_fee: float):
        self.student_id: int = student_id
        self.course_code: str = course_code
        self.base_fee: float = base_fee
        self.status: str = "Active"

    def calculate_tuition_fee(self) -> float:
        return self.base_fee


class WaitlistedEnrollment(Enrollment):
    """
    Extension demonstrating OCP compliance. Modifies behavior cleanly via subclassing.
    """
    def __init__(self, student_id: int, course_code: str, base_fee: float, waitlist_position: int):
        super().__init__(student_id, course_code, base_fee)
        self.waitlist_position: int = waitlist_position
        self.status: str = "Waitlisted"

    # Overriding fee calculations cleanly for waitlisted students without touching base class code
    def calculate_tuition_fee(self) -> float:
        return super().calculate_tuition_fee() * 0.10