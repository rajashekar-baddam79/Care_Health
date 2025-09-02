from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from .serializers import RegisterSerializer, PatientSerializer, DoctorSerializer, PatientDoctorMappingSerializer
from rest_framework.response import Response
from rest_framework import status
from .models import Patient, Doctor, PatientDoctorMapping
from rest_framework_simplejwt.views import TokenObtainPairView

# Create your views here.
# User Registration

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
        return Response({'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

#Login View
class LoginView(TokenObtainPairView):
    # Optionally customize serializer if required
    pass

# Patient Views

class PatientListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        all_patients = Patient.objects.filter(created_by=request.user)
        serialized_patients = PatientSerializer(all_patients, many=True)
        print('serialized_patients', serialized_patients, sep='-->>>')
        return Response(serialized_patients.data)
    
    def post(self, request):
        serializer = PatientSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response({"message": "Patient registered successfully"}, status=status.HTTP_201_CREATED)
        return Response({'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

class PatientDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            some_patient = Patient.objects.get(pk=pk, created_by=request.user)
            serialized_patient = PatientSerializer(some_patient)
            return Response(serialized_patient.data,  status=status.HTTP_200_OK)
        except Patient.DoesNotExist:
            return Response({"message": "Patient not found or you do not have permission to access."}, status=status.HTTP_404_NOT_FOUND)
            

    def put(self, request, pk):
        some_patient = Patient.objects.get(pk=pk, created_by=request.user)
        serialized_patient = PatientSerializer(some_patient, data=request.data)
        if serialized_patient.is_valid():
            serialized_patient.save(created_by=request.user)
            return Response({"message": "Patient updated successfully"}, status=status.HTTP_200_OK)
        else:
            return Response(serialized_patient.errors, status=status.HTTP_400_BAD_REQUEST)
            
    
    def delete(self, request, pk):
        patient = Patient.objects.filter(pk=pk, created_by=request.user)
        if not patient:
            return Response({'error': 'Patient does not exist or you do not have permission to delete.'}, status=status.HTTP_404_NOT_FOUND)
        patient.delete()
        return Response({'message': 'Patient deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


# Doctor Detail View
class DoctorListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        all_doctors = Doctor.objects.all()
        serialized_doctors = DoctorSerializer(all_doctors, many=True)
        print('serialized_doctors', serialized_doctors, sep='-->>>')
        return Response(serialized_doctors.data)
    
    def post(self, request):
        serializer = DoctorSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response({"message": "Doctor registered successfully"}, status=status.HTTP_201_CREATED)
        return Response({'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

class DoctorDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            some_doctor = Doctor.objects.get(pk=pk)
            serialized_doctor = DoctorSerializer(some_doctor)
            return Response(serialized_doctor.data, status=status.HTTP_200_OK)
        except Doctor.DoesNotExist:
            return Response({'message': 'Doctor does not exist.'}, status=status.HTTP_404_NOT_FOUND)

    def put(self, request, pk):
        some_doctor = Doctor.objects.get(pk=pk, created_by=request.user)
        serialized_doctor = DoctorSerializer(some_doctor, data=request.data)
        if serialized_doctor.is_valid():
            serialized_doctor.save()
            return Response({"message": "Doctor updated successfully"}, status=status.HTTP_200_OK)
        else:
            return Response(serialized_doctor.errors, status=status.HTTP_400_BAD_REQUEST)
    

    def delete(self, request, pk):
        doctor = Doctor.objects.filter(pk=pk, created_by=request.user)
        if not doctor:
            return Response({'error': 'Doctor does not exist or you do not have permission to delete.'}, status=status.HTTP_404_NOT_FOUND)
        doctor.delete()
        return Response({'message': 'Doctor deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


# Patient-Doctor Mapping Views
class MappingListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        mappings = PatientDoctorMapping.objects.all()
        serializer = PatientDoctorMappingSerializer(mappings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        patient_id = request.data.get('patient')
        doctor_id = request.data.get('doctor')

        # Ensure both are provided
        if not patient_id or not doctor_id:
            return Response({'error': 'Both patient and doctor IDs are required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Ensure the patient exists and belongs to the user
        try:
            patient = Patient.objects.get(id=patient_id)
        except Patient.DoesNotExist:
            return Response({'error': 'Patient not found.'}, status=status.HTTP_404_NOT_FOUND)

        if patient.created_by != request.user:
            return Response({'error': 'You can only assign doctors to your own patients.'}, status=status.HTTP_403_FORBIDDEN)

        # Continue with normal serialization
        serializer = PatientDoctorMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response({'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class MappingByPatientView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, patient_id):
        # 1. Check if patient exists
        try:
            patient = Patient.objects.get(pk=patient_id, created_by=request.user)
        except Patient.DoesNotExist:
            return Response({'message': 'Patient does not exist or you do not have permission to access..'}, status=status.HTTP_404_NOT_FOUND)
        
        mappings = PatientDoctorMapping.objects.filter(patient=patient)
        serializer = PatientDoctorMappingSerializer(mappings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class MappingDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id):
        mapping = PatientDoctorMapping.objects.filter(pk=id, patient__created_by=request.user).first()
        if not mapping:
            return Response(
                {'detail': 'Mapping not found or you do not have permission to delete.'},
                status=status.HTTP_404_NOT_FOUND
            )
        mapping.delete()
        return Response({'detail': 'Successfully removed a doctor from the patient.'}, status=status.HTTP_204_NO_CONTENT)

    