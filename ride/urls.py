from django.urls import path

from ride import views

urlpatterns = [
    path("rides/", views.RideListCreateView.as_view(), name="ride-list-create"),
    path("rides/<int:pk>/", views.RideDetailView.as_view(), name="ride-detail"),
    path(
        "ride-day-status/<int:pk>/",
        views.RideDayStatusUpdateView.as_view(),
        name="ride-day-status-update",
    ),
    path(
        "ride-requests/",
        views.RideRequestCreateView.as_view(),
        name="ride-request-create",
    ),
    path(
        "ride-requests/<int:pk>/",
        views.RideRequestUpdateView.as_view(),
        name="ride-request-update",
    ),
    path(
        "ride-requests/<int:pk>/approve/",
        views.RideRequestApproveView.as_view(),
        name="ride-request-approve",
    ),
    path(
        "ride-subscriptions/",
        views.RideSubscriptionCreateView.as_view(),
        name="ride-subscription-create",
    ),
]
