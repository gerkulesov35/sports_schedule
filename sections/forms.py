from django import forms

from .models import SportSection, TrainingSession


class SportSectionForm(forms.ModelForm):
    class Meta:
        model = SportSection
        fields = ('title', 'description', 'level', 'age_group', 'is_active')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class TrainingSessionForm(forms.ModelForm):
    class Meta:
        model = TrainingSession
        fields = ('section', 'hall', 'start_time', 'end_time', 'max_participants', 'status')
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, coach=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.coach = coach
        if coach is not None:
            self.fields['section'].queryset = SportSection.objects.filter(coach=coach, is_active=True)

    def save(self, commit=True):
        session = super().save(commit=False)
        if self.coach is not None:
            session.coach = self.coach
        if commit:
            session.save()
        return session
