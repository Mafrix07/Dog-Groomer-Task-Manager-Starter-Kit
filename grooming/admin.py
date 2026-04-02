from django.contrib import admin
from .models import Organization, Owner, Dog, Service, ServiceTaskTemplate, Appointment, Task

class ServiceTaskTemplateInline(admin.TabularInline):
    model = ServiceTaskTemplate
    extra = 1

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'plan', 'created_at')

@admin.register(Owner)
class OwnerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'email', 'status')
    search_fields = ('full_name', 'phone', 'email')
    list_filter = ('status', 'organization')

@admin.register(Dog)
class DogAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'breed', 'coat_type')
    search_fields = ('name', 'breed')
    list_filter = ('coat_type', 'behavior')
    
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if obj and obj.allergies:
            form.base_fields['allergies'].help_text = "⚠️ ATTENTION : CE CHIEN A DES ALLERGIES !"
        return form

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration_min', 'base_price', 'is_active')
    inlines = [ServiceTaskTemplateInline]

class TaskInline(admin.TabularInline):
    model = Task
    extra = 0
    readonly_fields = ('started_at', 'completed_at')

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('dog', 'service', 'date_time', 'status', 'employee')
    list_filter = ('status', 'date_time', 'employee')
    inlines = [TaskInline]

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'appointment', 'status', 'order')
    list_filter = ('status', 'appointment')
