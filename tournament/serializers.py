import re

from rest_framework import serializers

from .models import (
    PartnershipInterest,
    PlayerPosition,
    PlayerType,
    RegistrationKind,
    TournamentRegistration,
)

PHONE_RE = re.compile(r'^\+?[0-9][0-9\s\-()]{5,24}$')


class TournamentRegistrationSerializer(serializers.Serializer):
    """
    One endpoint for both tabs of the form. `kind` picks which fields are required.

    player:  fullName, email, phone, playerType, [organisation], [position], [message], consent
    partner: companyName, contactPerson, email, phone, partnershipInterest, [message], consent
    """

    kind = serializers.ChoiceField(choices=RegistrationKind.choices)
    email = serializers.EmailField(max_length=254)
    phone = serializers.CharField(max_length=30)
    message = serializers.CharField(required=False, allow_blank=True, default='', max_length=5000)
    consent = serializers.BooleanField()

    # Player
    fullName = serializers.CharField(required=False, allow_blank=True, max_length=150)
    organisation = serializers.CharField(required=False, allow_blank=True, default='', max_length=255)
    playerType = serializers.ChoiceField(choices=PlayerType.choices, required=False, allow_blank=True)
    position = serializers.ChoiceField(choices=PlayerPosition.choices, required=False, allow_blank=True)

    # Partner
    companyName = serializers.CharField(required=False, allow_blank=True, max_length=255)
    contactPerson = serializers.CharField(required=False, allow_blank=True, max_length=150)
    partnershipInterest = serializers.ChoiceField(
        choices=PartnershipInterest.choices, required=False, allow_blank=True
    )

    def validate_phone(self, value):
        value = value.strip()
        if not PHONE_RE.match(value):
            raise serializers.ValidationError('Enter a valid phone number, e.g. +254712345678.')
        return value

    def validate_consent(self, value):
        if not value:
            raise serializers.ValidationError('You must agree to be contacted by email.')
        return value

    def validate(self, attrs):
        errors = {}

        def require(field, message='This field is required.'):
            if not (attrs.get(field) or '').strip():
                errors[field] = message

        if attrs['kind'] == RegistrationKind.PLAYER:
            require('fullName')
            require('playerType')
        else:
            require('companyName')
            require('contactPerson')
            require('partnershipInterest')

        if errors:
            raise serializers.ValidationError(errors)
        return attrs

    def create(self, validated_data):
        is_player = validated_data['kind'] == RegistrationKind.PLAYER
        common = {
            'kind': validated_data['kind'],
            'email': validated_data['email'].strip().lower(),
            'phone': validated_data['phone'],
            'message': validated_data.get('message', '').strip(),
            'consent': True,
            'source_site': self.context.get('source_site', '')[:255],
        }
        if is_player:
            return TournamentRegistration.objects.create(
                **common,
                name=validated_data['fullName'].strip(),
                organisation=validated_data.get('organisation', '').strip(),
                player_type=validated_data['playerType'],
                position=validated_data.get('position') or PlayerPosition.ANY,
            )
        return TournamentRegistration.objects.create(
            **common,
            name=validated_data['contactPerson'].strip(),
            company_name=validated_data['companyName'].strip(),
            partnership_interest=validated_data['partnershipInterest'],
        )
