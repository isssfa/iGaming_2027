from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from coreconfig.service import email_service
from logs.utils import log_message
from security.permissions import ProtectedPostPermission

from .models import PartnershipInterest, PlayerPosition, PlayerType, RegistrationKind
from .serializers import TournamentRegistrationSerializer


def _choices(text_choices):
    return [value for value, _label in text_choices.choices]


def _source_site(request):
    """The website the form was posted from, only if it is an allowed origin."""
    origin = request.META.get('HTTP_ORIGIN', '')
    return origin if origin in getattr(settings, 'CORS_ALLOWED_ORIGINS', []) else ''


class TournamentOptionsView(APIView):
    """Dropdown options for the registration form, so both websites stay in sync."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                'playerTypes': _choices(PlayerType),
                'positions': _choices(PlayerPosition),
                'partnershipInterests': _choices(PartnershipInterest),
            },
            status=status.HTTP_200_OK,
        )


class TournamentRegistrationView(APIView):
    """Receives player and partner registrations. Requires a token from /api/security/csrf-token/."""

    permission_classes = [ProtectedPostPermission]
    rate_limit = '5/m'

    def post(self, request):
        serializer = TournamentRegistrationSerializer(
            data=request.data,
            context={'source_site': _source_site(request)},
        )
        if not serializer.is_valid():
            log_message(
                'WARNING',
                f'Tournament registration validation failed: {serializer.errors}',
                source_app='tournament_TournamentRegistrationView',
            )
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        registration = serializer.save()
        is_player = registration.kind == RegistrationKind.PLAYER

        try:
            subject = (
                f'⚽ New player registration - {registration.name}'
                if is_player
                else f'⚽ New partner registration - {registration.company_name}'
            )
            context = {
                'kind': registration.get_kind_display(),
                'is_player': is_player,
                'name': registration.name,
                'email': registration.email,
                'phone': registration.phone,
                'organisation': registration.organisation,
                'player_type': registration.player_type,
                'position': registration.position,
                'company_name': registration.company_name,
                'partnership_interest': registration.partnership_interest,
                'message': registration.message,
                'source_site': registration.source_site,
                'created_at': registration.created_at,
                'admin_url': request.build_absolute_uri(
                    f'/admin/tournament/tournamentregistration/{registration.id}/change/'
                ),
            }
            email_queue = email_service.send_email_task(
                email_type='tournament_registration',
                subject=subject,
                recipients=[settings.TOURNAMENT_NOTIFICATION_EMAIL],
                context=context,
                template_path='tournament/email/registration_notification.html',
                source_app='tournament_TournamentRegistrationView',
                related_model_id=registration.id,
            )
            email_sent = email_queue is not None
        except Exception as e:
            log_message(
                'ERROR',
                f'Failed to queue tournament registration email: {e}',
                source_app='tournament_TournamentRegistrationView',
            )
            email_sent = False

        registration.email_sent = email_sent
        registration.save(update_fields=['email_sent'])

        return Response(
            {
                'message': 'Registration received. The organising team will reply by email.',
                'id': registration.id,
            },
            status=status.HTTP_201_CREATED,
        )
