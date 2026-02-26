from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    User, Company, Employment, Customer,
    SalespersonHistory, Activity, ActivityParticipant, Reminder
)

admin.site.register(User, UserAdmin)

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'cnpj_nif', 'created_at')
    search_fields = ('name', 'cnpj_nif')

@admin.register(Employment)
class EmploymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'company', 'role', 'status')
    list_filter = ('role', 'status', 'company')

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'responsible_salesperson', 'created_at')
    list_filter = ('company',)
    search_fields = ('name', 'email')

@admin.register(SalespersonHistory)
class SalespersonHistoryAdmin(admin.ModelAdmin):
    list_display = ('customer', 'old_salesperson', 'new_salesperson', 'changed_at')
    readonly_fields = ('customer', 'old_salesperson', 'new_salesperson', 'changed_at')

class ActivityParticipantInline(admin.TabularInline):
    model = ActivityParticipant
    extra = 1

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ('title', 'activity_type', 'date_time', 'customer', 'creator')
    list_filter = ('activity_type', 'date_time')
    inlines = [ActivityParticipantInline]

@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ('user', 'message', 'date_time', 'is_completed')
    list_filter = ('is_completed', 'date_time')
