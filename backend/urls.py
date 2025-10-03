from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from members.views import CourseViewSet, EnrollmentViewSet, AuthRegisterView, AdminReportsViewSet
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions

router = routers.DefaultRouter()
router.register("courses", CourseViewSet, basename="course")
router.register("enrollments", EnrollmentViewSet, basename="enrollment")
router.register("register", AuthRegisterView, basename="register")
router.register("admin-reports", AdminReportsViewSet, basename="admin-reports")

schema_view = get_schema_view(openapi.Info(title="Course API", default_version="v1"), public=True, permission_classes=(permissions.AllowAny,))

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("swagger(<format>\.json|\.yaml)", schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path("swagger/", schema_view.with_ui("swagger", cache_timeout=0), name="schema-swagger-ui"),
]