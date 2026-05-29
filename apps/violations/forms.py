from django import forms
from .models import ViolationRecord


class ViolationSearchForm(forms.Form):
    status = forms.ChoiceField(
        choices=[('', '全部')] + ViolationRecord.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'layui-select'})
    )
    violation_type = forms.ChoiceField(
        choices=[('', '全部')] + ViolationRecord.TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'layui-select'})
    )
