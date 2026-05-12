from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from sections.models import CoachProfile
from .models import Profile


class SignUpForm(UserCreationForm):
    ROLE_CHOICES = (
        (Profile.Role.USER, 'Участник'),
        (Profile.Role.COACH, 'Тренер'),
    )

    first_name = forms.CharField(label='Имя', required=False)
    last_name = forms.CharField(label='Фамилия', required=False)
    email = forms.EmailField(label='Email', required=False)
    phone = forms.CharField(label='Телефон', required=False)
    role = forms.ChoiceField(label='Роль', choices=ROLE_CHOICES, widget=forms.RadioSelect)
    specialization = forms.CharField(label='Специализация тренера', required=False)
    experience_years = forms.IntegerField(label='Опыт работы, лет', required=False, min_value=0)
    bio = forms.CharField(label='О тренере', required=False, widget=forms.Textarea(attrs={'rows': 3}))

    class Meta:
        model = User
        fields = (
            'username', 'first_name', 'last_name', 'email', 'phone', 'role',
            'specialization', 'experience_years', 'bio', 'password1', 'password2',
        )

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('role') == Profile.Role.COACH and not cleaned_data.get('specialization'):
            self.add_error('specialization', 'Для тренера нужно указать специализацию.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit)
        user.first_name = self.cleaned_data.get('first_name', '')
        user.last_name = self.cleaned_data.get('last_name', '')
        user.email = self.cleaned_data.get('email', '')
        if commit:
            user.save()
            role = self.cleaned_data.get('role', Profile.Role.USER)
            Profile.objects.update_or_create(
                user=user,
                defaults={'phone': self.cleaned_data.get('phone', ''), 'role': role},
            )
            if role == Profile.Role.COACH:
                CoachProfile.objects.update_or_create(
                    user=user,
                    defaults={
                        'specialization': self.cleaned_data.get('specialization', ''),
                        'experience_years': self.cleaned_data.get('experience_years') or 0,
                        'bio': self.cleaned_data.get('bio', ''),
                    },
                )
        return user
