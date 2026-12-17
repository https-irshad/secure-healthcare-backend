import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from patients.models import Patient
from doctors.models import Doctor
from .models import Mapping

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def authenticate(api_client):
    def do_authenticate(user):
        api_client.force_authenticate(user=user)
    return do_authenticate

@pytest.mark.django_db
def test_create_mapping(api_client, authenticate):
    user = User.objects.create_user(username='testuser', password='testpassword')
    authenticate(user)
    patient = Patient.objects.create(first_name='TestPatient', gender='M', contact_phone='123', created_by=user)
    doctor = Doctor.objects.create(first_name='TestDoctor', last_name='MD', specialization='General', email='doc@example.com', phone='456', working_hospital='Test Hospital')

    url = reverse('mapping-list')
    data = {
        "patient_id": patient.id,
        "doctor_id": doctor.id
    }
    response = api_client.post(url, data, format='json')
    assert response.status_code == status.HTTP_201_CREATED
    assert Mapping.objects.count() == 1
    assert Mapping.objects.get().patient == patient
    assert Mapping.objects.get().doctor == doctor

@pytest.mark.django_db
def test_prevent_duplicate_mapping(api_client, authenticate):
    user = User.objects.create_user(username='testuser', password='testpassword')
    authenticate(user)
    patient = Patient.objects.create(first_name='TestPatient', gender='M', contact_phone='123', created_by=user)
    doctor = Doctor.objects.create(first_name='TestDoctor', last_name='MD', specialization='General', email='doc@example.com', phone='456', working_hospital='Test Hospital')

    Mapping.objects.create(patient=patient, doctor=doctor, assigned_by=user)

    url = reverse('mapping-list')
    data = {
        "patient_id": patient.id,
        "doctor_id": doctor.id
    }
    response = api_client.post(url, data, format='json')
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "This patient is already assigned to this doctor." in str(response.data)

@pytest.mark.django_db
def test_delete_mapping(api_client, authenticate):
    user = User.objects.create_user(username='testuser', password='testpassword')
    authenticate(user)
    patient = Patient.objects.create(first_name='TestPatient', gender='M', contact_phone='123', created_by=user)
    doctor = Doctor.objects.create(first_name='TestDoctor', last_name='MD', specialization='General', email='doc@example.com', phone='456', working_hospital='Test Hospital')

    mapping = Mapping.objects.create(patient=patient, doctor=doctor, assigned_by=user)

    url = reverse('mapping-detail', args=[mapping.id])
    response = api_client.delete(url)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert Mapping.objects.count() == 0
