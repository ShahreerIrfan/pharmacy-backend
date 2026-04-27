from django.urls import path
from . import views

urlpatterns = [
    path('', views.PrescriptionListCreateView.as_view(), name='prescription_list'),
    path('<int:pk>/', views.PrescriptionDetailView.as_view(), name='prescription_detail'),
    path('<int:pk>/review/', views.PrescriptionReviewView.as_view(), name='prescription_review'),
]
