import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from .models import Doctor

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def authenticate(api_client):
    def do_authenticate(user):
        api_client.force_authenticate(user=user)
    return do_authenticate

@pytest.mark.django_db
def test_get_doctor_list_unauthenticated(api_client):
    url = reverse('doctor-list')
    response = api_client.get(url)
    assert response.status_code == status.HTTP_200_OK

@pytest.mark.django_db
def test_create_doctor_authenticated(api_client, authenticate):
    user = User.objects.create_user(username='testuser', password='testpassword')
    authenticate(user)
    url = reverse('doctor-list')
    data = {
        "first_name": "Jane",
        "last_name": "Doe",
        "specialization": "Cardiologist",
        "email": "jane.doe@example.com",
        "phone": "0987654321",
        "working_hospital": "General Hospital"
    }
    response = api_client.post(url, data, format='json')
    assert response.status_code == status.HTTP_201_CREATED
    assert Doctor.objects.count() == 1
    assert Doctor.objects.get().email == 'jane.doe@example.com'

@pytest.mark.django_db
def test_create_doctor_unauthenticated(api_client):
    url = reverse('doctor-list')
    data = {
        "first_name": "Jane",
        "last_name": "Doe",
        "specialization": "Cardiologist",
        "email": "jane.doe@example.com",
        "phone": "0987654321",
        "working_hospital": "General Hospital"
    }
    response = api_client.post(url, data, format='json')
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
