from django import forms
from .models import FaultReport


class FaultReportForm(forms.ModelForm):
    class Meta:
        model = FaultReport
        fields = ['bike', 'fault_type', 'description', 'latitude', 'longitude', 'image']
        widgets = {
            'bike': forms.Select(attrs={'class': 'layui-select'}),
            'fault_type': forms.Select(attrs={'class': 'layui-select'}),
            'description': forms.Textarea(attrs={'class': 'layui-textarea', 'rows': 4}),
            'latitude': forms.NumberInput(attrs={'class': 'layui-input', 'step': '0.0000001'}),
            'longitude': forms.NumberInput(attrs={'class': 'layui-input', 'step': '0.0000001'}),
        }


class FaultUpdateForm(forms.ModelForm):
    class Meta:
        model = FaultReport
        fields = ['status', 'assigned_to']
        widgets = {
            'status': forms.Select(attrs={'class': 'layui-select'}),
            'assigned_to': forms.Select(attrs={'class': 'layui-select'}),
        }
