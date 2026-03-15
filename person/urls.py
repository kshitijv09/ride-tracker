from django.urls import path

from person import views

urlpatterns = [
    path("persons/", views.PersonListCreateView.as_view(), name="person-list-create"),
    path("persons/<int:pk>/", views.PersonDetailView.as_view(), name="person-detail"),
]
