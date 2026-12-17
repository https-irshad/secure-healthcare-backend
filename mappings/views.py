from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from .models import Mapping
from .serializers import MappingSerializer
from patients.models import Patient

class MappingViewSet(viewsets.ModelViewSet):
    queryset = Mapping.objects.all()
    serializer_class = MappingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Only show mappings where the patient belongs to the authenticated user
        return Mapping.objects.filter(patient__created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(assigned_by=self.request.user)

    @action(detail=True, methods=['get'], url_path='doctors')
    def doctors_for_patient(self, request, pk=None):
        try:
            patient = Patient.objects.get(pk=pk, created_by=request.user)
        except Patient.DoesNotExist:
            return Response({'detail': 'Patient not found or you do not have permission to access this patient.'}, status=status.HTTP_404_NOT_FOUND)

        mappings = Mapping.objects.filter(patient=patient)
        serializer = self.get_serializer(mappings, many=True)
        return Response(serializer.data)
