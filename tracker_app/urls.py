from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('edit/<int:shift_id>/', views.edit_shift_view, name='edit_shift'),
    path('delete/<int:shift_id>/', views.delete_shift_view, name='delete_shift'),
]