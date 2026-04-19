import logging
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def process_speaking_session(self, session_id: int):
    """Async ravishda session tahlil qiladi"""
    from .models import SpeakingSession, SpeakingResult
    from .services.ai_service import transcribe_audio, analyze_speaking

    try:
        session = SpeakingSession.objects.select_related('user').get(id=session_id)
        session.status = SpeakingSession.STATUS_PROCESSING
        session.save(update_fields=['status'])

        # Ovozni textga aylantirish
        if session.input_type == SpeakingSession.TYPE_AUDIO and session.audio_file:
            with session.audio_file.open('rb') as f:
                text = transcribe_audio(f)
            session.transcribed_text = text
            session.save(update_fields=['transcribed_text'])
        else:
            text = session.original_text

        # GPT-4 tahlil
        data = analyze_speaking(text)

        # Natijani saqlash
        SpeakingResult.objects.create(
            session=session,
            band_score=data['band_score'],
            fluency_score=data.get('fluency_score', 0),
            grammar_score=data.get('grammar_score', 0),
            vocabulary_score=data.get('vocabulary_score', 0),
            pronunciation_score=data.get('pronunciation_score', 0),
            grammar_analysis=data['grammar_analysis'],
            vocabulary_analysis=data['vocabulary_analysis'],
            pronunciation_feedback=data['pronunciation_feedback'],
            fluency_feedback=data['fluency_feedback'],
            strengths=data['strengths'],
            weaknesses=data['weaknesses'],
            recommendations=data['recommendations'],
            sample_answer=data.get('sample_answer', ''),
            ai_raw_response=data,
            processing_time=data.get('processing_time', 0),
        )

        session.status = SpeakingSession.STATUS_DONE
        session.save(update_fields=['status'])

        # Email yuborish
        send_result_email.delay(session_id)
        logger.info(f"Session {session_id} processed successfully.")

    except Exception as exc:
        logger.error(f"Session {session_id} failed: {exc}")
        try:
            session.status = SpeakingSession.STATUS_FAILED
            session.error_message = str(exc)
            session.save(update_fields=['status', 'error_message'])
        except Exception:
            pass
        raise self.retry(exc=exc)


@shared_task
def send_result_email(session_id: int):
    """Natija tayyor bo'lganda email yuboradi"""
    from .models import SpeakingSession

    try:
        session = SpeakingSession.objects.select_related('user', 'result').get(id=session_id)
        user = session.user
        result = session.result

        send_mail(
            subject=f"IELTS natijangiz tayyor — Band {result.band_score}",
            message=f"""
Assalomu alaykum, {user.first_name}!

Sizning IELTS Speaking natijangiz tayyor:

Band Score: {result.band_score} / 9.0
Daraja: {result.get_band_label()}

Kuchli tomonlar:
{result.strengths}

Tavsiyalar:
{result.recommendations}

To'liq natijani ko'rish uchun: http://yourdomain.com/speaking/result/{session_id}/

Omad!
IELTS Speaking AI jamoasi
            """.strip(),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=True,
        )
        logger.info(f"Result email sent to {user.email}")
    except Exception as e:
        logger.error(f"Email send error: {e}")