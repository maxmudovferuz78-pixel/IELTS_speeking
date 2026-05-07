import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.http import JsonResponse
from django.views import View
from .models import SpeakingSession, SpeakingResult
from .forms import SpeakingForm
from .tasks import process_speaking_session

logger = logging.getLogger(__name__)


class SpeakingHomeView(LoginRequiredMixin, View):
    def get(self, request):
        recent = SpeakingSession.objects.filter(
            user=request.user
        ).select_related('result')[:5]
        can_analyze = request.user.can_analyze()
        usage = request.user.get_today_usage()
        return render(request, 'speaking/home.html', {
            'recent': recent,
            'can_analyze': can_analyze,
            'usage': usage,
            'limit': request.user.daily_limit,
            'form': SpeakingForm(),
        })

    def post(self, request):
        if not request.user.can_analyze():
            messages.error(request, "Kunlik limitingiz tugadi. Pro rejaga o'ting!")
            return redirect('speaking:home')

        form = SpeakingForm(request.POST, request.FILES)
        if not form.is_valid():
            messages.error(request, "Ma'lumotlarni to'g'ri kiriting.")
            return redirect('speaking:home')

        audio = request.FILES.get('audio_file')
        text = form.cleaned_data.get('text_input', '').strip()

        if not audio and not text:
            messages.error(request, "Ovoz yoki matn kiriting!")
            return redirect('speaking:home')

        session = SpeakingSession.objects.create(
            user=request.user,
            input_type=SpeakingSession.TYPE_AUDIO if audio else SpeakingSession.TYPE_TEXT,
            audio_file=audio,
            original_text=text,
            status=SpeakingSession.STATUS_PENDING,
        )

        process_speaking_session.delay(session.id)
        logger.info(f"Session {session.id} created for user {request.user.email}")

        return redirect('speaking:processing', pk=session.id)


class ProcessingView(LoginRequiredMixin, View):
    def get(self, request, pk):
        session = get_object_or_404(SpeakingSession, pk=pk, user=request.user)
        return render(request, 'speaking/processing.html', {'session': session})


class SessionStatusView(LoginRequiredMixin, View):
    """AJAX — frontend polling uchun"""
    def get(self, request, pk):
        session = get_object_or_404(SpeakingSession, pk=pk, user=request.user)
        return JsonResponse({
            'status': session.status,
            'redirect': f'/speaking/result/{pk}/' if session.status == 'done' else None,
            'error': session.error_message if session.status == 'failed' else None,
        })


class ResultView(LoginRequiredMixin, View):
    def get(self, request, pk):
        session = get_object_or_404(
            SpeakingSession.objects.select_related('result'),
            pk=pk, user=request.user
        )
        if session.status != SpeakingSession.STATUS_DONE:
            return redirect('speaking:processing', pk=pk)
        return render(request, 'speaking/result.html', {
            'session': session,
            'result': session.result,
        })


class HistoryView(LoginRequiredMixin, View):
    def get(self, request):
        sessions = SpeakingSession.objects.filter(
            user=request.user,
            status=SpeakingSession.STATUS_DONE
        ).select_related('result')
        return render(request, 'speaking/history.html', {'sessions': sessions})