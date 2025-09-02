from django.contrib import admin
from .models import Workout


@admin.register(Workout)
class WorkoutAdmin(admin.ModelAdmin):
    """Admin configuration for Workout model."""
    
    list_display = ('exercise', 'weight', 'reps', 'feedback', 'date')
    list_filter = ('exercise', 'date', 'weight')
    search_fields = ('exercise', 'feedback')
    ordering = ('-date',)
    
    fieldsets = (
        ('Workout Details', {
            'fields': ('exercise', 'weight', 'reps')
        }),
        ('Additional Information', {
            'fields': ('feedback', 'date'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('date',)
    
    def get_queryset(self, request):
        """Optimize queryset for admin display."""
        return super().get_queryset(request).select_related()
