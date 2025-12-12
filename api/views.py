from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from django.shortcuts import get_object_or_404
from django.db.models import Q

from .models import User, Patient, Doctor, PatientDoctorMapping
from .serializers import (
    UserRegistrationSerializer,
    CustomTokenObtainPairSerializer,
    UserSerializer,
    PatientSerializer,
    DoctorSerializer,
    PatientDoctorMappingSerializer,
    PatientDoctorMappingListSerializer,
)


class RegisterView(generics.CreateAPIView):
    """View for user registration."""
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        return Response({
            'message': 'User registered successfully',
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    """View for user login."""
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]


class PatientViewSet(viewsets.ModelViewSet):
    """ViewSet for patient CRUD operations."""
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return patients created by the authenticated user."""
        return Patient.objects.filter(created_by=self.request.user)
    
    def perform_create(self, serializer):
        """Set the created_by field to the current user."""
        serializer.save(created_by=self.request.user)
    
    def retrieve(self, request, *args, **kwargs):
        """Get details of a specific patient."""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    def update(self, request, *args, **kwargs):
        """Update patient details."""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)
    
    def destroy(self, request, *args, **kwargs):
        """Delete a patient record."""
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({'message': 'Patient deleted successfully'}, status=status.HTTP_200_OK)


class DoctorViewSet(viewsets.ModelViewSet):
    """ViewSet for doctor CRUD operations."""
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        """Add a new doctor."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def list(self, request, *args, **kwargs):
        """Retrieve all doctors."""
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        """Get details of a specific doctor."""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    def update(self, request, *args, **kwargs):
        """Update doctor details."""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)
    
    def destroy(self, request, *args, **kwargs):
        """Delete a doctor record."""
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({'message': 'Doctor deleted successfully'}, status=status.HTTP_200_OK)


class PatientDoctorMappingViewSet(viewsets.ModelViewSet):
    """ViewSet for patient-doctor mapping operations."""
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PatientDoctorMappingListSerializer
        return PatientDoctorMappingSerializer
    
    def get_queryset(self):
        """Return all patient-doctor mappings."""
        return PatientDoctorMapping.objects.all().select_related('patient', 'doctor')
    
    def create(self, request, *args, **kwargs):
        """Assign a doctor to a patient."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        mapping = serializer.save()
        response_serializer = PatientDoctorMappingSerializer(mapping)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    def list(self, request, *args, **kwargs):
        """Retrieve all patient-doctor mappings."""
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        """Get details of a specific mapping."""
        instance = self.get_object()
        serializer = PatientDoctorMappingSerializer(instance)
        return Response(serializer.data)
    
    def destroy(self, request, *args, **kwargs):
        """Remove a doctor from a patient."""
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({'message': 'Mapping deleted successfully'}, status=status.HTTP_200_OK)


class PatientDoctorsListView(generics.ListAPIView):
    """View to get all doctors assigned to a specific patient."""
    serializer_class = PatientDoctorMappingListSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        patient_id = self.kwargs.get('patient_id')
        return PatientDoctorMapping.objects.filter(patient_id=patient_id).select_related('patient', 'doctor')
    
    def list(self, request, *args, **kwargs):
        patient_id = self.kwargs.get('patient_id')
        
        # Check if patient exists
        patient = get_object_or_404(Patient, id=patient_id)
        
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'patient_id': patient_id,
            'patient_name': patient.name,
            'doctors': serializer.data
        })

