from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser
import uuid

class User(AbstractUser):
    ROLE_ADMIN = "admin"
    ROLE_INSTRUCTOR = "instructor"
    ROLE_STUDENT = "student"
    ROLE_CHOICES = [
        (ROLE_ADMIN, "Admin"),
        (ROLE_INSTRUCTOR, "Instructor"),
        (ROLE_STUDENT, "Student"),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_STUDENT)

    def is_instructor(self):
        return self.role == self.ROLE_INSTRUCTOR

    def is_student(self):
        return self.role == self.ROLE_STUDENT

    def is_admin_role(self):
        return self.role == self.ROLE_ADMIN


class Course(models.Model):
    STATUS_PENDING = "PENDING"
    STATUS_APPROVED = "APPROVED"
    STATUS_REJECTED = "REJECTED"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_REJECTED, "Rejected"),
    ]

    instructor = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="courses", on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    description = models.TextField()
    duration_hours = models.PositiveIntegerField()
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Transaction(models.Model):
    STATUS_PENDING = "PENDING"
    STATUS_SUCCESS = "SUCCESS"
    STATUS_FAILED = "FAILED"
    STATUS_CHOICES = [(STATUS_PENDING, "Pending"), (STATUS_SUCCESS, "Success"), (STATUS_FAILED, "Failed")]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(null=True, blank=True)

    def __str__(self):
        return str(self.id)


class Enrollment(models.Model):
    PROG_NOT_STARTED = "NOT_STARTED"
    PROG_IN_PROGRESS = "IN_PROGRESS"
    PROG_COMPLETED = "COMPLETED"
    PROG_CHOICES = [
        (PROG_NOT_STARTED, "Not Started"),
        (PROG_IN_PROGRESS, "In Progress"),
        (PROG_COMPLETED, "Completed"),
    ]

    student = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="enrollments", on_delete=models.CASCADE)
    course = models.ForeignKey(Course, related_name="enrollments", on_delete=models.CASCADE)
    transaction = models.ForeignKey(Transaction, null=True, blank=True, on_delete=models.SET_NULL)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    progress = models.CharField(max_length=20, choices=PROG_CHOICES, default=PROG_NOT_STARTED)

    class Meta:
        unique_together = ("student", "course")

    def __str__(self):
        return f"{self.student.username} -> {self.course.title}"