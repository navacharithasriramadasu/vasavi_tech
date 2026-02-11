"""
Serializers for Authentication and User Management
"""

from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import User, UserProfile, NomineeRelationship, UserSession


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration
    """
    password = serializers.CharField(write_only=True, min_length=12)
    confirm_password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'mobile_number', 'email', 'first_name', 'last_name',
            'password', 'confirm_password', 'user_type', 'aadhaar_number'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'aadhaar_number': {'write_only': True}
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError("Passwords don't match")
        
        # Validate password strength
        try:
            validate_password(attrs['password'])
        except ValidationError as e:
            raise serializers.ValidationError({'password': e.messages})
        
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('confirm_password')
        password = validated_data.pop('password')
        
        # Set username as mobile number for uniqueness
        validated_data['username'] = validated_data['mobile_number']
        
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        
        return user


class UserLoginSerializer(serializers.Serializer):
    """
    Serializer for user login
    """
    mobile_number = serializers.CharField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        mobile_number = attrs.get('mobile_number')
        password = attrs.get('password')
        
        if mobile_number and password:
            user = authenticate(
                username=mobile_number,
                password=password
            )
            
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Must include mobile_number and password')


class OTPVerificationSerializer(serializers.Serializer):
    """
    Serializer for OTP verification
    """
    mobile_number = serializers.CharField()
    otp = serializers.CharField(max_length=6)
    
    def validate_otp(self, value):
        if not value.isdigit() or len(value) != 6:
            raise serializers.ValidationError('OTP must be 6 digits')
        return value


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile
    """
    user_full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_mobile_number = serializers.CharField(source='user.mobile_number', read_only=True)
    user_type = serializers.CharField(source='user.user_type', read_only=True)
    
    class Meta:
        model = UserProfile
        fields = [
            'user_full_name', 'user_mobile_number', 'user_type',
            'date_of_birth', 'gender', 'permanent_address', 'temporary_address',
            'pincode', 'preferred_language', 'sms_enabled', 'ivr_enabled',
            'ussd_enabled', 'has_smartphone', 'internet_access',
            'digital_literacy_level', 'pan_number', 'voter_id'
        ]
        read_only_fields = ['user']
    
    def validate_pincode(self, value):
        if not value.isdigit() or len(value) != 6:
            raise serializers.ValidationError('PIN code must be 6 digits')
        return value


class NomineeRelationshipSerializer(serializers.ModelSerializer):
    """
    Serializer for nominee relationships
    """
    nominee_name = serializers.CharField(source='nominee.get_full_name', read_only=True)
    nominee_mobile = serializers.CharField(source='nominee.mobile_number', read_only=True)
    land_owner_name = serializers.CharField(source='land_owner.get_full_name', read_only=True)
    
    class Meta:
        model = NomineeRelationship
        fields = [
            'id', 'nominee', 'nominee_name', 'nominee_mobile',
            'land_owner_name', 'relationship_type', 'relationship_description',
            'can_consent_mutations', 'can_view_records', 'can_initiate_actions',
            'is_active', 'is_verified', 'created_at', 'expires_at'
        ]
        read_only_fields = ['land_owner', 'verified_by', 'verification_date']
    
    def validate_nominee(self, value):
        """Validate nominee is not the same as land owner"""
        request = self.context.get('request')
        if request and value == request.user:
            raise serializers.ValidationError("You cannot nominate yourself")
        return value


class UserSessionSerializer(serializers.ModelSerializer):
    """
    Serializer for user sessions
    """
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = UserSession
        fields = [
            'id', 'session_key', 'ip_address', 'device_type',
            'country', 'state', 'city', 'is_active', 'last_activity',
            'logout_time', 'is_suspicious', 'risk_score', 'created_at'
        ]
        read_only_fields = ['user', 'session_key']


class UserSerializer(serializers.ModelSerializer):
    """
    Basic user serializer
    """
    profile = UserProfileSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'mobile_number', 'user_type', 'mobile_verified',
            'is_kyc_verified', 'is_feature_phone_user', 'created_at',
            'profile'
        ]
        read_only_fields = [
            'id', 'username', 'mobile_verified', 'is_kyc_verified',
            'is_feature_phone_user', 'created_at'
        ]
