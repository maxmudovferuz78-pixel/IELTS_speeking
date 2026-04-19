from django import forms


class SpeakingForm(forms.Form):
    audio_file = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={'accept': 'audio/*', 'class': 'hidden'}),
    )
    text_input = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-textarea',
            'placeholder': 'Inglizcha so\'zlaganingizni shu yerga yozing...',
            'rows': 6,
        }),
        max_length=5000,
    )

    def clean(self):
        cleaned = super().clean()
        audio = cleaned.get('audio_file')
        text = cleaned.get('text_input', '').strip()
        if not audio and not text:
            raise forms.ValidationError("Ovoz yoki matn kiriting!")
        return cleaned