from rest_framework import generics

from person.models import Person
from person.permissions import IsPersonOwnerOrReadOnly
from person.serializers import PersonSerializer


class PersonListCreateView(generics.ListCreateAPIView):
    queryset = Person.objects.all()
    serializer_class = PersonSerializer


class PersonDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Person.objects.all()
    serializer_class = PersonSerializer
    permission_classes = [IsPersonOwnerOrReadOnly]
