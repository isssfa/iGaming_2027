from django import forms
from django.core.exceptions import ValidationError
from .models import Exhibitor


class ExhibitorAdminForm(forms.ModelForm):
    """Custom form for Exhibitor admin with validation for exhibition tier availability."""

    class Meta:
        model = Exhibitor
        fields = '__all__'

    def clean_exhibition_tier(self):
        tier = self.cleaned_data.get('exhibition_tier')
        if not tier:
            return tier

        if self.instance and self.instance.pk:
            current_tier_id = (
                Exhibitor.objects.filter(pk=self.instance.pk)
                .values_list('exhibition_tier_id', flat=True)
                .first()
            )
            if current_tier_id == tier.pk:
                return tier

        if tier.total_sold >= tier.total_avalibility:
            raise ValidationError(
                f"'{tier.name}' is already full. "
                f"Availability: {tier.total_avalibility}, "
                f"Already sold: {tier.total_sold}. "
                f"Cannot assign additional exhibitors.",
                code='tier_full',
            )
        if tier.total_sold + 1 > tier.total_avalibility:
            raise ValidationError(
                f"Cannot assign exhibitor to '{tier.name}'. "
                f"Adding this exhibitor would exceed availability. "
                f"Current: {tier.total_sold}/{tier.total_avalibility}",
                code='exceeds_availability',
            )

        return tier
