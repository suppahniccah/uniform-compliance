from rest_framework import serializers
from .models import DetectionLog, User, Camera

class DetectionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = DetectionLog
        fields = ('id', 'timestamp', 'status', 'location', 'student', 'violation_type')

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'role')
        read_only_fields = ('id',)

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = super().create(validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user

class CameraSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Camera
        fields = (
            'id', 'name', 'location', 'ip_address', 'use_ip_camera',
            'enabled', 'sensitivity', 'alert_on_detection', 'resolution'
        )

class TodayStatsSerializer(serializers.Serializer):
    compliant = serializers.IntegerField()
    nonCompliant = serializers.IntegerField()
    totalDetections = serializers.IntegerField()

class RecentAlertSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    timestamp = serializers.DateTimeField(format="%H:%M:%S")
    type = serializers.CharField(source='violation_type')
    camera = serializers.CharField(source='location')

class CameraDetectionSerializer(serializers.Serializer):
    camera = serializers.CharField()
    last_detection = serializers.DateTimeField(format="%H:%M:%S")