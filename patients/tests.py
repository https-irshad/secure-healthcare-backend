import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from .models import Patient

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def authenticate(api_client):
    def do_authenticate(user):
        api_client.force_authenticate(user=user)
    return do_authenticate

@pytest.mark.django_db
def test_create_patient(api_client, authenticate):
    user = User.objects.create_user(username='testuser', password='testpassword')
    authenticate(user)
    url = reverse('patient-list')
    data = {
        "first_name": "John",
        "last_name": "Doe",
        "gender": "M",
        "contact_phone": "1234567890"
    }
    response = api_client.post(url, data, format='json')
    assert response.status_code == status.HTTP_201_CREATED
    assert Patient.objects.count() == 1
    assert Patient.objects.get().created_by == user

@pytest.mark.django_db
def test_get_patient_list_returns_only_owned_patients(api_client, authenticate):
    user1 = User.objects.create_user(username='user1', password='password')
    user2 = User.objects.create_user(username='user2', password='password')
    Patient.objects.create(first_name='Patient1', created_by=user1, gender='F', contact_phone='1')
    Patient.objects.create(first_name='Patient2', created_by=user2, gender='M', contact_phone='2')

    authenticate(user1)
    url = reverse('patient-list')
    response = api_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]['first_name'] == 'Patient1'
