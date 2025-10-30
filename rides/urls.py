from django.urls import path
from .views import RegisterView, LoginView
from .views import (
    CreateRideView, ListRidesView, RequestRideView,
    DriverRideRequestsView, UpdateRideRequestStatusView, CreateRatingView, UserRatingsView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('rides/create/', CreateRideView.as_view(), name='create_ride'),
    path('rides/', ListRidesView.as_view(), name='list_rides'),
    path('rides/request/', RequestRideView.as_view(), name='request_ride'),
    path('rides/requests/', DriverRideRequestsView.as_view(), name='driver_requests'),
    path('rides/requests/<int:pk>/update/', UpdateRideRequestStatusView.as_view(), name='update_request_status'),
    
    path('ratings/create/', CreateRatingView.as_view(), name='create_rating'),
    path('ratings/', UserRatingsView.as_view(), name='user_ratings'),
]

