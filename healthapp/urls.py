from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    path('auth/register/', views.RegisterView.as_view()),
    path('auth/login/', views.LoginView.as_view()),
    path('auth/token/refresh/', TokenRefreshView.as_view()),

    # Patient APIs
    path('patients/', views.PatientListCreateView.as_view()),
    path('patients/<int:pk>/', views.PatientDetailView.as_view()),

    # Doctor APIs
    path('doctors/', views.DoctorListCreateView.as_view()),
    path('doctors/<int:pk>/', views.DoctorDetailView.as_view()),

    # Mappings
    path('mappings/', views.MappingListCreateView.as_view()),
    path('mappings/patient/<int:patient_id>/', views.MappingByPatientView.as_view()),
    path('mappings/<int:id>/', views.MappingDeleteView.as_view()),
]
