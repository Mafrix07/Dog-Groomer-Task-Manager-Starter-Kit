from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Appointment, Task

@receiver(post_save, sender=Appointment)
def generate_tasks_on_confirmation(sender, instance, created, **kwargs):
    """
    Génère automatiquement les tâches lors de la création d'un rendez-vous 
    ou quand il passe au statut 'confirmé'.
    """
    if created or instance.status == 'confirmed':
        # On vérifie si les tâches n'existent pas déjà pour éviter les doublons
        if not instance.tasks.exists():
            templates = instance.service.task_templates.all()
            tasks_to_create = []
            
            for template in templates:
                tasks_to_create.append(
                    Task(
                        appointment=instance,
                        title=template.title,
                        description=template.description,
                        order=template.order,
                        estimated_min=template.estimated_min,
                        status='todo'
                    )
                )
            
            if tasks_to_create:
                Task.objects.bulk_create(tasks_to_create)
