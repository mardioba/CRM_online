from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import pre_save
from django.dispatch import receiver

class User(AbstractUser):
    # Custom User model
    phone = models.CharField(max_length=20, blank=True, null=True)

class Company(models.Model):
    name = models.CharField(max_length=255)
    cnpj_nif = models.CharField(max_length=50, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Employment(models.Model):
    ROLE_CHOICES = (
        ('OWNER', 'Proprietário'),
        ('ADMIN', 'Administrador'),
        ('EMPLOYEE', 'Funcionário Comum')
    )
    STATUS_CHOICES = (
        ('PENDING', 'Pendente'),
        ('APPROVED', 'Aprovado'),
        ('REJECTED', 'Rejeitado')
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='employments')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employees')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='EMPLOYEE')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'company')

    def __str__(self):
        return f"{self.user.username} - {self.company.name} ({self.get_role_display()})"

class Customer(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='customers')
    responsible_salesperson = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='managed_customers')
    name = models.CharField(max_length=255)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class SalespersonHistory(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='sales_history')
    old_salesperson = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='old_sales_records')
    new_salesperson = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='new_sales_records')
    changed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Historico de {self.customer.name} - {self.changed_at.strftime('%d/%m/%Y %H:%M')}"

class Activity(models.Model):
    TYPE_CHOICES = (
        ('MEETING', 'Reunião'),
        ('VISIT', 'Visita'),
        ('CALL', 'Ligação')
    )
    title = models.CharField(max_length=255)
    activity_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    description = models.TextField(blank=True)
    date_time = models.DateTimeField()
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='activities')
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_activities')
    participants = models.ManyToManyField(User, through='ActivityParticipant', related_name='invited_activities')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.customer.name}"

class ActivityParticipant(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pendente'),
        ('ACCEPTED', 'Aceito'),
        ('REJECTED', 'Rejeitado')
    )
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')

    class Meta:
        unique_together = ('activity', 'user')

class Reminder(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reminders')
    message = models.CharField(max_length=255)
    date_time = models.DateTimeField()
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Lembrete para {self.user.username} em {self.date_time.strftime('%d/%m/%Y %H:%M')}"


# Signals
@receiver(pre_save, sender=Customer)
def log_salesperson_change(sender, instance, **kwargs):
    if instance.pk:
        old_customer = Customer.objects.get(pk=instance.pk)
        if old_customer.responsible_salesperson != instance.responsible_salesperson:
            SalespersonHistory.objects.create(
                customer=instance,
                old_salesperson=old_customer.responsible_salesperson,
                new_salesperson=instance.responsible_salesperson
            )
