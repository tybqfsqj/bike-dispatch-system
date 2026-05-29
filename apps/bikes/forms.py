from django import forms
from .models import Bike, ParkingZone


class BikeForm(forms.ModelForm):
    class Meta:
        model = Bike
        fields = ['bike_no', 'model', 'status', 'parking_zone', 'region', 'purchase_date', 'last_maintained']
        widgets = {
            'bike_no': forms.TextInput(attrs={'class': 'layui-input'}),
            'model': forms.TextInput(attrs={'class': 'layui-input'}),
            'status': forms.Select(attrs={'class': 'layui-select'}),
            'parking_zone': forms.Select(attrs={'class': 'layui-select'}),
            'region': forms.TextInput(attrs={'class': 'layui-input'}),
            'purchase_date': forms.DateInput(attrs={'class': 'layui-input', 'type': 'date'}),
            'last_maintained': forms.DateInput(attrs={'class': 'layui-input', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            pass


class ParkingZoneForm(forms.ModelForm):
    class Meta:
        model = ParkingZone
        fields = ['name', 'boundary', 'capacity', 'price_per_km', 'status', 'region']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'layui-input'}),
            'boundary': forms.HiddenInput(),
            'capacity': forms.NumberInput(attrs={'class': 'layui-input'}),
            'price_per_km': forms.NumberInput(attrs={'class': 'layui-input', 'step': '0.5', 'min': '0'}),
            'status': forms.Select(attrs={'class': 'layui-select'}),
            'region': forms.TextInput(attrs={'class': 'layui-input'}),
        }


class ParkingZoneEditForm(forms.ModelForm):
    class Meta:
        model = ParkingZone
        fields = ["name", "capacity", "price_per_km", "status", "region", "boundary", "center_lat", "center_lng"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "layui-input"}),
            "capacity": forms.NumberInput(attrs={"class": "layui-input"}),
            "price_per_km": forms.NumberInput(attrs={"class": "layui-input", "step": "0.5", "min": "0"}),
            "status": forms.Select(attrs={"class": "layui-select"}),
            "region": forms.TextInput(attrs={"class": "layui-input"}),
            "boundary": forms.HiddenInput(),
            "center_lat": forms.HiddenInput(),
            "center_lng": forms.HiddenInput(),
        }
