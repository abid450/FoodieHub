# accounts/serializers.py - যোগ করুন

from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, EmailOTP, LoginSession, LoginLog
from .utils import parse_device_info, get_location_from_ip, get_isp_from_ip, generate_session_token


class TwoFactorLoginSerializer(serializers.Serializer):
    """
    Step 1: Login with email/password
    """
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)
    
    def validate(self, data):
        email = data.get('email')
        password = data.get('password')
        
        user = None

        try:
            user_obj = User.objects.get(email=email)
            user =  authenticate(username=user_obj.username, password=password)
        
        except User.DoesNotExist:
            pass
        
        if not user:
            raise serializers.ValidationError("Invalid email or password")
        
        # Check if user is active
        if not user.is_active:
            raise serializers.ValidationError("Account is deactivated")
        
        
        data['user'] = user
        return data


class TwoFactorOTPSendSerializer(serializers.Serializer):
    """
    Resend OTP
    """
    email = serializers.EmailField(required=True)
    otp_code = serializers.CharField(min_length=6, max_length=6, required=True)
    remember_device = serializers.BooleanField(default=False)
    


class TwoFactorVerifySerializer(serializers.Serializer):
    """
    Step 2: Verify OTP and complete login
    """
    email = serializers.EmailField(required=True)
    otp_code = serializers.CharField(min_length=6, max_length=6)
    remember_device = serializers.BooleanField(default=False)


class TwoFAEnableSerializer(serializers.Serializer):
    """
    Enable 2FA for user
    """
    pass  # No fields needed, just POST request


class TwoFADisableSerializer(serializers.Serializer):
    """
    Disable 2FA for user
    """
    otp_code = serializers.CharField(min_length=6, max_length=6, required=True)


class LoginSessionSerializer(serializers.ModelSerializer):
    """
    Serializer for login session info
    """
    duration_minutes = serializers.SerializerMethodField()
    
    class Meta:
        model = LoginSession
        fields = [
            'id', 'device_type', 'device_name', 'browser', 'os',
            'ip_address', 'location', 'login_time', 'last_activity',
            'logout_time', 'is_active', 'duration_minutes'
        ]
    
    def get_duration_minutes(self, obj):
        return obj.get_duration()