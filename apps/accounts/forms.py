import re
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import User


def validate_phone(value):
    if value and not re.match(r'^1[3-9]\d{9}$', value):
        raise forms.ValidationError('请输入有效的手机号码')


class LoginForm(AuthenticationForm):
    username = forms.CharField(label='用户名', widget=forms.TextInput(attrs={'class': 'layui-input', 'placeholder': '请输入用户名'}))
    password = forms.CharField(label='密码', widget=forms.PasswordInput(attrs={'class': 'layui-input', 'placeholder': '请输入密码'}))


class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(label='密码', min_length=6, error_messages={'min_length': '密码长度不能少于6位'}, widget=forms.PasswordInput(attrs={'class': 'layui-input', 'placeholder': '请输入密码（至少6位）'}))
    password2 = forms.CharField(label='确认密码', widget=forms.PasswordInput(attrs={'class': 'layui-input', 'placeholder': '请再次输入密码'}))
    phone = forms.CharField(label='手机号', required=False, validators=[validate_phone], widget=forms.TextInput(attrs={'class': 'layui-input', 'placeholder': '请输入手机号（用于接收验证码）'}))

    class Meta:
        model = User
        fields = ['username', 'real_name', 'phone', 'role']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'layui-input', 'placeholder': '请输入用户名'}),
            'real_name': forms.TextInput(attrs={'class': 'layui-input', 'placeholder': '请输入真实姓名'}),
            'phone': forms.TextInput(attrs={'class': 'layui-input', 'placeholder': '请输入手机号（用于接收验证码）'}),
            'role': forms.Select(attrs={'class': 'layui-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['role'].choices = [('', '请选择角色')] + [
            c for c in User.ROLE_CHOICES if c[0] != User.ROLE_SUPERVISOR
        ]

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('两次密码不一致')
        if cleaned_data.get('role') == User.ROLE_SUPERVISOR:
            raise forms.ValidationError('不允许注册监管用户')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['real_name', 'phone', 'email']
        widgets = {
            'real_name': forms.TextInput(attrs={'class': 'layui-input'}),
            'phone': forms.TextInput(attrs={'class': 'layui-input'}),
            'email': forms.EmailInput(attrs={'class': 'layui-input'}),
        }


class UserAddForm(forms.ModelForm):
    password = forms.CharField(label="密码", widget=forms.PasswordInput(attrs={"class": "layui-input"}))
    phone = forms.CharField(label="手机号", required=False, validators=[validate_phone], widget=forms.TextInput(attrs={"class": "layui-input"}))

    class Meta:
        model = User
        fields = ["username", "real_name", "phone", "email", "role", "password"]
        widgets = {
            "username": forms.TextInput(attrs={"class": "layui-input"}),
            "real_name": forms.TextInput(attrs={"class": "layui-input"}),
            "email": forms.EmailInput(attrs={"class": "layui-input"}),
            "role": forms.Select(attrs={"class": "layui-select"}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user


class UserEditForm(forms.ModelForm):
    new_password = forms.CharField(
        label="重置密码", required=False, min_length=6,
        error_messages={"min_length": "密码长度不能少于6位"},
        widget=forms.PasswordInput(attrs={"class": "layui-input", "placeholder": "留空则不修改密码"}),
    )

    class Meta:
        model = User
        fields = ["username", "real_name", "phone", "email", "role", "is_active"]
        widgets = {
            "username": forms.TextInput(attrs={"class": "layui-input"}),
            "real_name": forms.TextInput(attrs={"class": "layui-input"}),
            "phone": forms.TextInput(attrs={"class": "layui-input"}),
            "email": forms.EmailInput(attrs={"class": "layui-input"}),
            "role": forms.Select(attrs={"class": "layui-select"}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        new_pw = self.cleaned_data.get("new_password")
        if new_pw:
            user.set_password(new_pw)
        if commit:
            user.save()
        return user
