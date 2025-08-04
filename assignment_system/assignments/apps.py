from django.apps import AppConfig

class AssignmentsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'assignments'   # <-- This line MUST be present and correct

    def ready(self):
        import assignments.signals  # if you have signals
