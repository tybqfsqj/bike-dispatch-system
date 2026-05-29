from django import forms
from .models import Appeal


class AppealForm(forms.ModelForm):
    class Meta:
        model = Appeal
        fields = ['reason', 'evidence']
        widgets = {
            'reason': forms.Textarea(attrs={'class': 'layui-textarea', 'rows': 5, 'placeholder': '请详细说明申诉理由'}),
        }


class AppealReviewForm(forms.ModelForm):
    class Meta:
        model = Appeal
        fields = ['status', 'review_comment']
        widgets = {
            'status': forms.Select(attrs={'class': 'layui-select'}),
            'review_comment': forms.Textarea(attrs={'class': 'layui-textarea', 'rows': 4}),
        }
