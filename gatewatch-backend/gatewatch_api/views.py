from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import ListAPIView, RetrieveUpdateAPIView
from rest_framework import viewsets
from datetime import date
from django.db.models import Max

from .models import DetectionLog, User, Camera
from .serializers import TodayStatsSerializer, RecentAlertSerializer, UserSerializer, DetectionLogSerializer, CameraSettingsSerializer
from .permissions import IsAdminUser, IsSecurityUser

class SecurityStatsView(APIView):
    permission_classes = [IsAuthenticated, IsSecurityUser]

    def get(self, request):
        today = date.today()

        compliant = DetectionLog.objects.filter(timestamp__date=today, status='compliant').count()
        non_compliant = DetectionLog.objects.filter(timestamp__date=today, status='non-compliant').count()
        total_detections = compliant + non_compliant

        stats = {
            'compliant': compliant,
            'nonCompliant': non_compliant,
            'totalDetections': total_detections,
        }

        serializer = TodayStatsSerializer(stats)
        return Response(serializer.data, status=status.HTTP_200_OK)

class RecentAlertsView(APIView):
    permission_classes = [IsAuthenticated, IsSecurityUser]

    def get(self, request):
        # Fetch the most recent 5 non-compliant logs
        recent_alerts = DetectionLog.objects.filter(status='non-compliant').order_by('-timestamp')[:5]

        serializer = RecentAlertSerializer(recent_alerts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class UserViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """
    queryset = User.objects.all().order_by('id')
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]

    # You can customize methods, e.g., to handle password updates
    def partial_update(self, request, *args, **kwargs):
        user = self.get_object()
        serializer = self.get_serializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        # Manually handle password hashing if provided
        if 'password' in request.data:
            user.set_password(request.data['password'])
            user.save()

        self.perform_update(serializer)
        return Response(serializer.data)

class CameraDetectionsView(APIView):
    permission_classes = [IsAuthenticated, IsSecurityUser]

    def get(self, request):
        # Find the latest detection time for each unique camera location
        latest_detections = DetectionLog.objects.values('location').annotate(last_detection=Max('timestamp'))

        # You'll need to manually format the data to match your frontend
        formatted_data = []
        for det in latest_detections:
            formatted_data.append({
                'camera': det['location'],
                'last_detection': det['last_detection'].strftime("%H:%M:%S")
            })

        return Response(formatted_data, status=status.HTTP_200_OK)

class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        today = date.today()

        compliant = DetectionLog.objects.filter(timestamp__date=today, status='compliant').count()
        non_compliant = DetectionLog.objects.filter(timestamp__date=today, status='non-compliant').count()
        total_students_logged = compliant + non_compliant

        stats = {
            'totalStudents': total_students_logged,
            'compliant': compliant,
            'nonCompliant': non_compliant,
            'activeAlerts': 0  # Since we removed alerts
        }
        return Response(stats, status=status.HTTP_200_OK)

class RecentLogsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        recent_logs = DetectionLog.objects.order_by('-timestamp')[:10]
        serializer = RecentAlertSerializer(recent_logs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class GetUserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # The `request.user` is automatically populated by JWTAuthentication
        user_data = UserSerializer(request.user).data
        return Response(user_data, status=status.HTTP_200_OK)

class ComplianceLogListView(ListAPIView):
    """
    API endpoint that returns a list of all compliance logs.
    """
    queryset = DetectionLog.objects.all().order_by('-timestamp')
    serializer_class = DetectionLogSerializer
    permission_classes = [IsAuthenticated]

class CameraSettingsView(RetrieveUpdateAPIView):
    queryset = Camera.objects.all()
    serializer_class = CameraSettingsSerializer
    lookup_field = 'name'  # Use camera name as lookup field
    permission_classes = [IsAuthenticated, IsSecurityUser]

    def get_object(self):
        # Retrieve the camera based on its name, e.g., 'Camera 1 - Main Gate Left'
        return self.queryset.get(name=self.kwargs['name'])
