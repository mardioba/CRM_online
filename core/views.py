from django.shortcuts import redirect
from django.views.generic import TemplateView, ListView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse_lazy
from django.utils import timezone
from .models import Company, Employment, Customer, Activity, Reminder, ActivityParticipant
from django.db import models

# Mixins de Controle de Acesso
class CompanyAdminRequiredMixin(UserPassesTestMixin):
    """
    Verifica se o usuário é ADMIN ou OWNER na empresa que ele está acessando.
    A lógica real dependeria de como o ID da empresa está na URL ou na sessão.
    Aqui usamos a sessão como exemplo ('company_id').
    """
    def test_func(self):
        company_id = self.request.session.get('company_id')
        if not company_id:
            return False
        return Employment.objects.filter(
            user=self.request.user,
            company_id=company_id,
            status='APPROVED',
            role__in=['OWNER', 'ADMIN']
        ).exists()

class EmploymentRequiredMixin(UserPassesTestMixin):
    """
    Verifica se o usuário é um funcionário aprovado.
    """
    def test_func(self):
        company_id = self.request.session.get('company_id')
        if not company_id:
            return False
        return Employment.objects.filter(
            user=self.request.user,
            company_id=company_id,
            status='APPROVED'
        ).exists()


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = now.replace(hour=23, minute=59, second=59, microsecond=999999)

        # Lembretes do dia para o usuário logado
        context['reminders'] = Reminder.objects.filter(
            user=self.request.user,
            is_completed=False,
            date_time__range=(start_of_day, end_of_day)
        ).order_by('date_time')

        # Atividades pendentes / futuras para o usuário logado
        # Seja criador ou participante aceito/pendente
        context['activities'] = Activity.objects.filter(
            models.Q(creator=self.request.user) |
            models.Q(participants=self.request.user)
        ).filter(date_time__gte=now).distinct().order_by('date_time')
        
        return context


class TeamManagementView(LoginRequiredMixin, CompanyAdminRequiredMixin, ListView):
    template_name = 'team_management.html'
    model = Employment
    context_object_name = 'employments'

    def get_queryset(self):
        company_id = self.request.session.get('company_id')
        return Employment.objects.filter(company_id=company_id).select_related('user')


class ActivityCreateView(LoginRequiredMixin, EmploymentRequiredMixin, CreateView):
    model = Activity
    fields = ['title', 'activity_type', 'description', 'date_time', 'customer']
    template_name = 'activity_form.html'
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        form.instance.creator = self.request.user
        response = super().form_valid(form)
        
        # Lógica para adicionar participantes vindos do request (ex. multi-select no form)
        participant_ids = self.request.POST.getlist('participants')
        if participant_ids:
            for p_id in participant_ids:
                ActivityParticipant.objects.create(
                    activity=self.object,
                    user_id=p_id,
                    status='PENDING'
                )
            
            # Recupera emails para disparo (usando dummy console mode)
            participants = self.object.participants.all()
            recipient_list = [p.email for p in participants if p.email]
            
            if recipient_list:
                send_mail(
                    subject=f"Convite: {self.object.title}",
                    message=f"Você foi convidado para a atividade '{self.object.title}' marcada para {self.object.date_time.strftime('%d/%m/%Y %H:%M')}.",
                    from_email=settings.DEFAULT_FROM_EMAIL or 'noreply@crm.local',
                    recipient_list=recipient_list,
                    fail_silently=True,
                )
                
        return response

class CustomerCreateView(LoginRequiredMixin, EmploymentRequiredMixin, CreateView):
    model = Customer
    fields = ['name', 'email', 'phone', 'responsible_salesperson']
    template_name = 'customer_form.html'
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        company_id = self.request.session.get('company_id')
        form.instance.company_id = company_id
        return super().form_valid(form)

# Outras CBVs para List/Update/Delete de Customers e Activities...
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin

class HelpView(LoginRequiredMixin, TemplateView):
    template_name = 'help.html'
