from rest_framework import serializers
from .models import Mapping
from patients.models import Patient
from doctors.models import Doctor

class MappingSerializer(serializers.ModelSerializer):
    patient_id = serializers.PrimaryKeyRelatedField(queryset=Patient.objects.all(), source='patient')
    doctor_id = serializers.PrimaryKeyRelatedField(queryset=Doctor.objects.all(), source='doctor')

    class Meta:
        model = Mapping
        fields = ('id', 'patient_id', 'doctor_id', 'assigned_by', 'assigned_at')
        read_only_fields = ('assigned_by', 'assigned_at')

    def validate(self, data):
        patient = data['patient']
        doctor = data['doctor']
        request = self.context.get('request', None)

        if request and request.user != patient.created_by:
            raise serializers.ValidationError("You can only assign doctors to your own patients.")

        if Mapping.objects.filter(patient=patient, doctor=doctor).exists():
            raise serializers.ValidationError("This patient is already assigned to this doctor.")

        return data
