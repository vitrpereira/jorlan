from django.db import models


class Workout(models.Model):
    """Model for storing workout entries."""
    exercise = models.CharField(max_length=100)
    weight = models.FloatField(help_text="Weight in kg")
    reps = models.IntegerField()
    feedback = models.TextField(blank=True, help_text="User feedback about the workout")
    date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date']
        verbose_name = "Workout"
        verbose_name_plural = "Workouts"
    
    def __str__(self):
        return f"{self.exercise} - {self.weight}kg x{self.reps} on {self.date.strftime('%Y-%m-%d %H:%M')}"
    
    def get_formatted_date(self):
        """Return formatted date for display."""
        return self.date.strftime('%Y-%m-%d %H:%M')
