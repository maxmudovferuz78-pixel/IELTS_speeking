import time
import json
import logging
from openai import OpenAI
from django.conf import settings

logger = logging.getLogger(__name__)

client = OpenAI(api_key=settings.OPENAI_API_KEY)

SYSTEM_PROMPT = """
You are a certified IELTS examiner with 15 years of experience.
Analyze the given English speaking text and provide a detailed IELTS Speaking band score assessment.

Return ONLY valid JSON with this exact structure:
{
  "band_score": 6.5,
  "fluency_score": 6.0,
  "grammar_score": 7.0,
  "vocabulary_score": 6.5,
  "pronunciation_score": 6.5,
  "grammar_analysis": "Detailed grammar feedback here...",
  "vocabulary_analysis": "Vocabulary range and accuracy feedback...",
  "pronunciation_feedback": "Pronunciation patterns and clarity...",
  "fluency_feedback": "Speech flow and hesitation patterns...",
  "strengths": "Key strong points of this speaker...",
  "weaknesses": "Areas that need improvement...",
  "recommendations": "Specific actionable study tips...",
  "sample_answer": "A model answer demonstrating Band 8+ level..."
}

Band scoring criteria:
- 9: Expert user - complete operational command
- 8: Very good user - occasional inaccuracies
- 7: Good user - handles complex language well
- 6: Competent user - generally effective despite inaccuracies
- 5: Modest user - partial command, coping strategies
- 4: Limited user - basic competence in familiar situations
- 3: Extremely limited user
- 2-1: Intermittent/no real communication
"""


def transcribe_audio(audio_file) -> str:
    """Ovoz faylini textga aylantiradi (Whisper API)"""
    try:
        logger.info(f"Transcribing audio: {audio_file.name}")
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            language="en",
            response_format="text"
        )
        return transcript.strip()
    except Exception as e:
        logger.error(f"Transcription error: {e}")
        raise


def analyze_speaking(text: str) -> dict:
    """GPT-4 orqali IELTS tahlili"""
    try:
        start_time = time.time()
        logger.info(f"Analyzing text of length: {len(text)}")

        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Analyze this IELTS speaking response:\n\n{text}"}
            ],
            temperature=0.2,
            max_tokens=2000,
            response_format={"type": "json_object"}
        )

        raw = response.choices[0].message.content
        data = json.loads(raw)
        data['processing_time'] = round(time.time() - start_time, 2)

        logger.info(f"Analysis complete. Band: {data.get('band_score')} | Time: {data['processing_time']}s")
        return data

    except json.JSONDecodeError as e:
        logger.error(f"JSON parse error: {e}")
        raise ValueError("AI javobi noto'g'ri formatda keldi")
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise