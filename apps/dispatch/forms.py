from django import forms
from .models import DispatchOrder


class DispatchOrderForm(forms.ModelForm):
    class Meta:
        model = DispatchOrder
        fields = ['order_type', 'priority', 'status', 'assigned_to', 'fault_report', 'bikes', 'source_zone', 'target_zone', 'description', 'scheduled_at']
        widgets = {
            'order_type': forms.Select(attrs={'class': 'layui-select'}),
            'priority': forms.Select(attrs={'class': 'layui-select'}),
            'status': forms.Select(attrs={'class': 'layui-select'}),
            'assigned_to': forms.Select(attrs={'class': 'layui-select'}),
            'fault_report': forms.Select(attrs={'class': 'layui-select'}),
            'bikes': forms.SelectMultiple(attrs={'class': 'layui-select'}),
            'source_zone': forms.Select(attrs={'class': 'layui-select'}),
            'target_zone': forms.Select(attrs={'class': 'layui-select'}),
            'description': forms.Textarea(attrs={'class': 'layui-textarea', 'rows': 4}),
            'scheduled_at': forms.DateTimeInput(attrs={'class': 'layui-input', 'type': 'datetime-local'}),
        }


class AcceptForm(forms.Form):
    acceptance_note = forms.CharField(
        label="验收备注",
        widget=forms.Textarea(attrs={"class": "layui-textarea", "rows": 3}),
    )
    acceptance_photo = forms.ImageField(
        label="验收照片", required=False,
        widget=forms.FileInput(attrs={"class": "layui-upload-file"}),
    )


class TransferForm(forms.Form):
    to_user = forms.IntegerField(widget=forms.HiddenInput())
    reason = forms.CharField(
        label="转派原因",
        widget=forms.Textarea(attrs={"class": "layui-textarea", "rows": 2}),
    )
