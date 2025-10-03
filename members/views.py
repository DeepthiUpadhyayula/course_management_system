from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import Course, Enrollment, Transaction, User
from .serializers import CourseSerializer, EnrollmentSerializer, TransactionSerializer, UserRegistrationSerializer
from .permissions import IsInstructor, IsAdminRole, IsStudent
from django.db.models import Count, Sum, Q
import uuid, random, logging

logger = logging.getLogger(__name__)

class AuthRegisterView(viewsets.GenericViewSet):
    permission_classes = (AllowAny,)
    serializer_class = UserRegistrationSerializer

    @action(detail=False, methods=["post"])
    def register(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        logger.info("New user registered", extra={"user": user.username})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all().order_by("-created_at")
    serializer_class = CourseSerializer

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsInstructor()]
        if self.action in ["approve", "reject", "reports"]:
            return [IsAuthenticated(), IsAdminRole()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)
        logger.info("Course created", extra={"instructor": self.request.user.username, "title": serializer.validated_data.get("title")})

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_authenticated and self.request.user.role == "student":
            # students only see approved courses
            return qs.filter(status=Course.STATUS_APPROVED)
        return qs

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        course = self.get_object()
        course.status = Course.STATUS_APPROVED
        course.save()
        logger.info("Course approved", extra={"course": course.title, "admin": request.user.username})
        return Response({"status": "approved"})

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        course = self.get_object()
        course.status = Course.STATUS_REJECTED
        course.save()
        logger.info("Course rejected", extra={"course": course.title, "admin": request.user.username})
        return Response({"status": "rejected"})


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all().order_by("-enrolled_at")
    serializer_class = EnrollmentSerializer

    def get_permissions(self):
        if self.action in ["create"]:
            return [IsAuthenticated(), IsStudent()]
        return [IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        student = request.user
        course_id = request.data.get("course")
        try:
            course = Course.objects.get(pk=course_id, status=Course.STATUS_APPROVED)
        except Course.DoesNotExist:
            return Response({"detail": "Course not available for enrollment"}, status=400)

        # simulate payment
        trans = Transaction.objects.create(amount=course.fee, status=Transaction.STATUS_SUCCESS if random.random() > 0.1 else Transaction.STATUS_FAILED)
        if trans.status != Transaction.STATUS_SUCCESS:
            logger.info("Transaction failed", extra={"student": student.username, "course": course.title})
            return Response({"detail": "Payment failed", "transaction_id": str(trans.id)}, status=402)

        enrollment = Enrollment.objects.create(student=student, course=course, transaction=trans)
        logger.info("Student enrolled", extra={"student": student.username, "course": course.title, "transaction": str(trans.id)})
        serializer = self.get_serializer(enrollment)
        return Response(serializer.data, status=201)


class AdminReportsViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsAdminRole]

    @action(detail=False, methods=["get"])
    def analytics(self, request):
        # students enrolled per course + revenue
        from django.db.models import Sum
        courses = Course.objects.all().annotate(
            student_count=Count("enrollments"),
            revenue=Sum("enrollments__transaction__amount", filter=Q(enrollments__transaction__status=Transaction.STATUS_SUCCESS))
        ).values("id", "title", "student_count", "revenue")

        enroll_stats = Enrollment.objects.aggregate(
            active=Count("id", filter=Q(progress__in=[Enrollment.PROG_NOT_STARTED, Enrollment.PROG_IN_PROGRESS])),
            completed=Count("id", filter=Q(progress=Enrollment.PROG_COMPLETED))
        )

        return Response({"courses": list(courses), "enrollment_summary": enroll_stats})