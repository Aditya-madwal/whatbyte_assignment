from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User, Patient, Doctor, PatientDoctorMapping


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True, label='Confirm Password')
    name = serializers.CharField(source='first_name', required=True)
    
    class Meta:
        model = User
        fields = ('email', 'name', 'password', 'password2')
    
    def validate(self, attrs):
        email = attrs.get('email')
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError({"email": "A user with this email already exists."})
        if User.objects.filter(username=email).exists():
            raise serializers.ValidationError({"email": "A user with this email already exists."})
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2')
        username = validated_data.get('email')
        user = User.objects.create_user(username=username, **validated_data)
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom token serializer to include user details."""
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['email'] = user.email
        token['name'] = user.name
        return token


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user details."""
    name = serializers.CharField(source='first_name', read_only=True)
    
    class Meta:
        model = User
        fields = ('id', 'email', 'name', 'date_joined')
        read_only_fields = ('id', 'date_joined')


class PatientSerializer(serializers.ModelSerializer):
    """Serializer for patient model."""
    created_by = UserSerializer(read_only=True)
    gender_display = serializers.CharField(source='get_gender_display', read_only=True)
    
    class Meta:
        model = Patient
        fields = ('id', 'name', 'age', 'gender', 'gender_display', 'phone', 'email', 
                  'address', 'created_by', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_by', 'created_at', 'updated_at')
    
    def validate_age(self, value):
        if value < 0 or value > 150:
            raise serializers.ValidationError("Age must be between 0 and 150.")
        return value


class DoctorSerializer(serializers.ModelSerializer):
    """Serializer for doctor model."""
    class Meta:
        model = Doctor
        fields = ('id', 'name', 'specialization', 'phone', 'email', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def validate_email(self, value):
        if Doctor.objects.filter(email=value).exclude(id=self.instance.id if self.instance else None).exists():
            raise serializers.ValidationError("A doctor with this email already exists.")
        return value


class PatientDoctorMappingSerializer(serializers.ModelSerializer):
    """Serializer for patient-doctor mapping."""
    patient = PatientSerializer(read_only=True)
    doctor = DoctorSerializer(read_only=True)
    patient_id = serializers.IntegerField(write_only=True)
    doctor_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = PatientDoctorMapping
        fields = ('id', 'patient', 'doctor', 'patient_id', 'doctor_id', 'assigned_at')
        read_only_fields = ('id', 'patient', 'doctor', 'assigned_at')
    
    def validate(self, attrs):
        patient_id = attrs.get('patient_id')
        doctor_id = attrs.get('doctor_id')
        
        if not Patient.objects.filter(id=patient_id).exists():
            raise serializers.ValidationError({"patient_id": "Patient with this ID does not exist."})
        
        if not Doctor.objects.filter(id=doctor_id).exists():
            raise serializers.ValidationError({"doctor_id": "Doctor with this ID does not exist."})
        
        # Check if mapping already exists
        if PatientDoctorMapping.objects.filter(patient_id=patient_id, doctor_id=doctor_id).exists():
            raise serializers.ValidationError("This doctor is already assigned to this patient.")
        
        return attrs
    
    def create(self, validated_data):
        patient_id = validated_data.pop('patient_id')
        doctor_id = validated_data.pop('doctor_id')
        
        patient = Patient.objects.get(id=patient_id)
        doctor = Doctor.objects.get(id=doctor_id)
        
        mapping = PatientDoctorMapping.objects.create(
            patient=patient,
            doctor=doctor
        )
        return mapping


class PatientDoctorMappingListSerializer(serializers.ModelSerializer):
    """Simplified serializer for listing patient-doctor mappings."""
    patient_name = serializers.CharField(source='patient.name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)
    doctor_specialization = serializers.CharField(source='doctor.specialization', read_only=True)
    
    class Meta:
        model = PatientDoctorMapping
        fields = ('id', 'patient_id', 'patient_name', 'doctor_id', 'doctor_name', 
                  'doctor_specialization', 'assigned_at')

