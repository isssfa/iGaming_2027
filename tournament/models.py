from django.db import models


class RegistrationKind(models.TextChoices):
    PLAYER = 'player', 'Player'
    PARTNER = 'partner', 'Partner'


class PlayerType(models.TextChoices):
    FORMER_PRO = 'Former national-team or professional player', 'Former national-team or professional player'
    COACH_REFEREE = 'Coach or referee', 'Coach or referee'
    DELEGATE = 'Summit delegate', 'Summit delegate'
    SPONSOR_REP = 'Sponsor or partner representative', 'Sponsor or partner representative'


class PlayerPosition(models.TextChoices):
    ANY = 'Any', 'Any'
    GOALKEEPER = 'Goalkeeper', 'Goalkeeper'
    DEFENDER = 'Defender', 'Defender'
    MIDFIELDER = 'Midfielder', 'Midfielder'
    FORWARD = 'Forward', 'Forward'


class PartnershipInterest(models.TextChoices):
    HEADLINE_SPONSOR = 'Headline sponsor', 'Headline sponsor'
    CHARITY_PARTNER = 'Charity partner', 'Charity partner'
    STRATEGIC_PARTNER = 'Strategic partner', 'Strategic partner'
    DONOR = 'Individual or corporate donor', 'Individual or corporate donor'
    NOT_SURE = 'Not sure yet', 'Not sure yet'


class TournamentRegistration(models.Model):
    """A player or partner registration for the charity soccer tournament."""

    kind = models.CharField(max_length=10, choices=RegistrationKind.choices, db_index=True)

    # Shared fields. For partners, `name` is the contact person.
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    message = models.TextField(blank=True, default='')
    consent = models.BooleanField(default=False, help_text='Agreed to be contacted by email.')

    # Player only
    organisation = models.CharField(max_length=255, blank=True, default='')
    player_type = models.CharField(max_length=60, choices=PlayerType.choices, blank=True, default='')
    position = models.CharField(max_length=20, choices=PlayerPosition.choices, blank=True, default='')

    # Partner only
    company_name = models.CharField(max_length=255, blank=True, default='')
    partnership_interest = models.CharField(
        max_length=40, choices=PartnershipInterest.choices, blank=True, default=''
    )

    # Which website the form was sent from (Origin header).
    source_site = models.CharField(max_length=255, blank=True, default='')

    email_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Tournament registration'
        verbose_name_plural = 'Tournament registrations'

    def __str__(self):
        who = self.company_name if self.kind == RegistrationKind.PARTNER else self.name
        return f'{self.get_kind_display()}: {who} <{self.email}>'
