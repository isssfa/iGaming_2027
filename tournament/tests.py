from unittest.mock import patch

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from coreconfig.text import split_list_field
from security.models import APICSRFToken

from .models import RegistrationKind, TournamentRegistration

REGISTER_URL = '/api/tournament/register/'


class SplitListFieldTests(TestCase):
    def test_lines_keep_commas(self):
        text = 'Branding at venue, entrance and stage\r\nTwo VIP passes\n\n'
        self.assertEqual(
            split_list_field(text),
            ['Branding at venue, entrance and stage', 'Two VIP passes'],
        )

    def test_single_line_still_splits_on_commas(self):
        self.assertEqual(split_list_field('Logo, Two passes ,'), ['Logo', 'Two passes'])

    def test_single_item_with_comma_and_trailing_newline(self):
        self.assertEqual(split_list_field('Logo on stage, banners and website\n'),
                         ['Logo on stage, banners and website'])

    def test_empty(self):
        self.assertEqual(split_list_field(None), [])
        self.assertEqual(split_list_field(''), [])


@override_settings(ENABLE_ORIGIN_VALIDATION=False, TOURNAMENT_NOTIFICATION_EMAIL='team@example.com')
@patch('tournament.views.email_service.send_email_task', return_value=object())
class TournamentRegistrationTests(TestCase):
    def setUp(self):
        from django.core.cache import cache
        cache.clear()
        self.client = APIClient()

    def _post(self, payload):
        token, _ = APICSRFToken.generate_token()
        return self.client.post(REGISTER_URL, payload, format='json', HTTP_X_CSRF_TOKEN=token)

    def test_player_registration(self, send):
        res = self._post({
            'kind': 'player',
            'fullName': 'Jane Doe',
            'email': 'Jane@Example.com',
            'phone': '+254 712 345 678',
            'playerType': 'Coach or referee',
            'position': 'Defender',
            'message': 'Happy to help, any day.',
            'consent': True,
        })
        self.assertEqual(res.status_code, 201, res.data)
        reg = TournamentRegistration.objects.get()
        self.assertEqual(reg.kind, RegistrationKind.PLAYER)
        self.assertEqual(reg.email, 'jane@example.com')
        self.assertEqual(reg.position, 'Defender')
        self.assertTrue(reg.email_sent)
        self.assertEqual(send.call_args.kwargs['recipients'], ['team@example.com'])

    def test_partner_registration_with_new_interest(self, send):
        for interest in ['Headline sponsor', 'Charity partner', 'Strategic partner',
                         'Individual or corporate donor']:
            res = self._post({
                'kind': 'partner',
                'companyName': 'Acme Ltd',
                'contactPerson': 'John Roe',
                'email': 'john@acme.com',
                'phone': '+254712345678',
                'partnershipInterest': interest,
                'consent': True,
            })
            self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(TournamentRegistration.objects.filter(kind='partner').count(), 4)

    def test_partner_requires_company_and_interest(self, send):
        res = self._post({
            'kind': 'partner', 'email': 'a@b.com', 'phone': '+254712345678', 'consent': True,
        })
        self.assertEqual(res.status_code, 400)
        self.assertIn('companyName', res.data)
        self.assertIn('contactPerson', res.data)
        self.assertIn('partnershipInterest', res.data)

    def test_rejects_unknown_interest_and_missing_consent(self, send):
        res = self._post({
            'kind': 'partner', 'companyName': 'A', 'contactPerson': 'B', 'email': 'a@b.com',
            'phone': '+254712345678', 'partnershipInterest': 'Gold sponsor', 'consent': False,
        })
        self.assertEqual(res.status_code, 400)
        self.assertIn('partnershipInterest', res.data)
        self.assertIn('consent', res.data)

    def test_requires_csrf_token(self, send):
        res = self.client.post(REGISTER_URL, {'kind': 'player'}, format='json')
        self.assertEqual(res.status_code, 403)

    def test_options_endpoint(self, send):
        res = self.client.get('/api/tournament/options/')
        self.assertEqual(res.status_code, 200)
        self.assertIn('Individual or corporate donor', res.data['partnershipInterests'])
