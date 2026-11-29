"""
Serializers for bookings app
"""
from rest_framework import serializers
from rest_framework.fields import SerializerMethodField
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Booking, Passenger, BookingExtra
from flights.serializers import FlightSerializer
from accounts.serializers import UserSerializer


def _days_until_flight(booking):
    flight = getattr(booking, 'flight', None)
    if flight is None:
        return None
    departure = getattr(flight, 'departure_time', None)
    if departure is None:
        return None
    if timezone.is_naive(departure):
        departure = timezone.make_aware(departure, timezone.get_current_timezone())
    today = timezone.localtime(timezone.now()).date()
    return (timezone.localtime(departure).date() - today).days


class BaseBookingSerializer(serializers.ModelSerializer):
    """
    Base serializer for Booking-related models with common fields
    """
    uuid = serializers.UUIDField(read_only=True)
    metadata = serializers.JSONField(read_only=True, required=False, allow_null=True)
    
    class Meta:
        abstract = True
        read_only_fields = ('id', 'uuid', 'created_at', 'updated_at', 'metadata')
    
    def to_representation(self, instance):
        """Override to add computed fields"""
        data = super().to_representation(instance)
        return data


class PassengerSerializer(serializers.ModelSerializer):
    """
    Serializer for Passenger model
    """
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Passenger
        fields = [
            'id', 'booking', 'first_name', 'last_name', 'full_name',
            'date_of_birth', 'gender', 'nationality', 'passenger_type',
            'passport_number', 'passport_expiry', 'national_id',
            'seat_number', 'special_meal', 'wheelchair_assistance',
            'special_assistance', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'full_name']
    
    def get_full_name(self, obj):
        """Return passenger's full name"""
        return obj.get_full_name()


class BookingExtraSerializer(serializers.ModelSerializer):
    """
    Serializer for BookingExtra model
    """
    class Meta:
        model = BookingExtra
        fields = [
            'id', 'booking', 'service_type', 'service_name',
            'quantity', 'unit_price', 'total_price', 'created_at'
        ]
        read_only_fields = ['id', 'total_price', 'created_at']
    
    def validate(self, attrs):
        """Validate and calculate total price"""
        if 'unit_price' in attrs and 'quantity' in attrs:
            attrs['total_price'] = attrs['unit_price'] * attrs['quantity']
        return attrs


class BookingSerializer(BaseBookingSerializer):
    """
    Serializer for Booking model with UUID and computed fields
    """
    user_email = serializers.EmailField(source='user.email', read_only=True)
    flight_number = serializers.CharField(source='flight.flight_number', read_only=True)
    passenger_count = SerializerMethodField()
    is_refundable = SerializerMethodField()
    can_modify = SerializerMethodField()
    booking_ip = serializers.CharField(read_only=True, required=False, allow_null=True)
    days_until_flight = SerializerMethodField()
    
    class Meta(BaseBookingSerializer.Meta):
        model = Booking
        fields = [
            'id', 'uuid', 'booking_reference', 'user', 'user_email', 'flight',
            'flight_number', 'booking_type', 'cabin_class',
            'base_price', 'extras_price', 'taxes', 'total_amount',
            'status', 'booking_source', 'special_requests',
            'cancellation_reason', 'cancelled_at', 'passenger_count',
            'is_refundable', 'can_modify', 'days_until_flight', 'booking_ip', 'metadata',
            'hold_expires_at', 'nira_pnr', 'nira_ticket_numbers',
            'nira_session_id', 'ticket_issued_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'uuid', 'booking_reference', 'created_at', 'updated_at',
            'cancelled_at', 'passenger_count', 'is_refundable', 'can_modify',
            'user_email', 'flight_number', 'days_until_flight', 'booking_ip', 'metadata',
            'hold_expires_at', 'nira_pnr', 'nira_ticket_numbers',
            'nira_session_id', 'ticket_issued_at',
        ]
    
    def get_passenger_count(self, obj):
        """Get passenger count breakdown"""
        return obj.get_passenger_count()
    
    def get_is_refundable(self, obj):
        """Check if booking is refundable"""
        return obj.is_refundable()
    
    def get_can_modify(self, obj):
        """Check if booking can be modified"""
        return obj.can_modify()

    def get_days_until_flight(self, obj):
        return _days_until_flight(obj)


class BookingDetailSerializer(BaseBookingSerializer):
    """
    Detailed serializer for Booking model with nested objects and statistics
    """
    user_detail = UserSerializer(source='user', read_only=True)
    flight_detail = FlightSerializer(source='flight', read_only=True)
    passengers = PassengerSerializer(many=True, read_only=True)
    extras = BookingExtraSerializer(many=True, read_only=True)
    passenger_count = SerializerMethodField()
    is_refundable = SerializerMethodField()
    can_modify = SerializerMethodField()
    days_until_flight = SerializerMethodField()
    refund_amount = SerializerMethodField()
    booking_ip = serializers.CharField(read_only=True, required=False, allow_null=True)
    
    class Meta(BaseBookingSerializer.Meta):
        model = Booking
        fields = [
            'id', 'uuid', 'booking_reference', 'user', 'user_detail', 'flight',
            'flight_detail', 'booking_type', 'cabin_class',
            'base_price', 'extras_price', 'taxes', 'total_amount',
            'status', 'booking_source', 'special_requests',
            'cancellation_reason', 'cancelled_at', 'passengers',
            'extras', 'passenger_count', 'is_refundable', 'can_modify',
            'days_until_flight', 'refund_amount', 'booking_ip', 'metadata',
            'hold_expires_at', 'nira_pnr', 'nira_ticket_numbers',
            'nira_session_id', 'ticket_issued_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'uuid', 'booking_reference', 'created_at', 'updated_at',
            'cancelled_at', 'passenger_count', 'is_refundable', 'can_modify',
            'user_detail', 'flight_detail', 'passengers', 'extras',
            'days_until_flight', 'refund_amount', 'booking_ip', 'metadata',
            'hold_expires_at', 'nira_pnr', 'nira_ticket_numbers',
            'nira_session_id', 'ticket_issued_at',
        ]
    
    def get_passenger_count(self, obj):
        """Get passenger count breakdown"""
        return obj.get_passenger_count()
    
    def get_is_refundable(self, obj):
        """Check if booking is refundable"""
        return obj.is_refundable()
    
    def get_can_modify(self, obj):
        """Check if booking can be modified"""
        return obj.can_modify()

    def get_days_until_flight(self, obj):
        return _days_until_flight(obj)

    def get_refund_amount(self, obj):
        if not getattr(obj, 'flight', None):
            return None
        from .utils import calculate_refund_amount
        return calculate_refund_amount(obj)


class BookingCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating bookings
    """
    passengers = PassengerSerializer(many=True, write_only=True)
    extras = BookingExtraSerializer(many=True, write_only=True, required=False)
    
    class Meta:
        model = Booking
        fields = [
            'flight', 'booking_type', 'cabin_class',
            'base_price', 'extras_price', 'taxes', 'total_amount',
            'booking_source', 'special_requests', 'passengers', 'extras'
        ]
    
    def create(self, validated_data):
        """Create booking with passengers and extras"""
        passengers_data = validated_data.pop('passengers')
        extras_data = validated_data.pop('extras', [])
        
        # Set user from request
        validated_data['user'] = self.context['request'].user
        
        # Generate booking reference (should be done in model or utils)
        from .utils import generate_booking_reference
        validated_data['booking_reference'] = generate_booking_reference()
        
        booking = Booking.objects.create(**validated_data)
        
        # Create passengers
        for passenger_data in passengers_data:
            Passenger.objects.create(booking=booking, **passenger_data)
        
        # Create extras
        for extra_data in extras_data:
            BookingExtra.objects.create(booking=booking, **extra_data)
        
        return booking
