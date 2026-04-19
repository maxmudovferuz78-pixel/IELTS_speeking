from django.db import models
from django.conf import settings


class SpeakingSession(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_PROCESSING = 'processing'
    STATUS_DONE = 'done'
    STATUS_FAILED = 'failed'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Kutilmoqda'),
        (STATUS_PROCESSING, 'Tahlil qilinmoqda'),
        (STATUS_DONE, 'Tayyor'),
        (STATUS_FAILED, 'Xato'),
    ]

    TYPE_AUDIO = 'audio'
    TYPE_TEXT = 'text'
    TYPE_CHOICES = [
        (TYPE_AUDIO, 'Ovoz'),
        (TYPE_TEXT, 'Matn'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sessions'
    )
    input_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    audio_file = models.FileField(upload_to='audio/%Y/%m/', null=True, blank=True)
    original_text = models.TextField(blank=True)
    transcribed_text = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Speaking Session'
        verbose_name_plural = 'Speaking Sessions'

    def __str__(self):
        return f"{self.user.email} - {self.get_status_display()} - {self.created_at:%d/%m/%Y}"


class SpeakingResult(models.Model):
    session = models.OneToOneField(
        SpeakingSession,
        on_delete=models.CASCADE,
        related_name='result'
    )
    band_score = models.FloatField()
    fluency_score = models.FloatField(default=0)
    grammar_score = models.FloatField(default=0)
    vocabulary_score = models.FloatField(default=0)
    pronunciation_score = models.FloatField(default=0)

    grammar_analysis = models.TextField()
    vocabulary_analysis = models.TextField()
    pronunciation_feedback = models.TextField()
    fluency_feedback = models.TextField()
    strengths = models.TextField()
    weaknesses = models.TextField()
    recommendations = models.TextField()
    sample_answer = models.TextField(blank=True)

    ai_raw_response = models.JSONField(default=dict)
    processing_time = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Speaking Result'
        verbose_name_plural = 'Speaking Results'

    def __str__(self):
        return f"Band {self.band_score} - {self.session.user.email}"

    def get_band_label(self):
        score = self.band_score
        if score >= 8.5: return "Expert"
        if score >= 7.0: return "Good User"
        if score >= 5.5: return "Competent User"
        if score >= 4.0: return "Limited User"
        return "Basic User"

    def get_band_color(self):
        score = self.band_score
        if score >= 7.0: return "green"
        if score >= 5.5: return "blue"
        if score >= 4.0: return "amber"
        return "red"