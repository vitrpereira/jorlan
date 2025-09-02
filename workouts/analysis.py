from datetime import datetime, timedelta
from typing import Dict, List, Optional
from django.db.models import Q
from .models import Workout


class WorkoutAnalyzer:
    """Analyzes workout data and provides insights and recommendations."""
    
    def __init__(self):
        """Initialize the analyzer."""
        pass
    
    def analyze_exercise_progress(self, exercise: str, days_back: int = 30) -> Dict:
        """
        Analyze progress for a specific exercise over time.
        
        Args:
            exercise: Name of the exercise to analyze
            days_back: Number of days to look back for analysis
            
        Returns:
            Dictionary containing analysis results
        """
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        # Get workouts for the exercise within the time period
        workouts = Workout.objects.filter(
            exercise__iexact=exercise,
            date__gte=cutoff_date
        ).order_by('date')
        
        if not workouts.exists():
            return {
                'exercise': exercise,
                'message': f"No {exercise} workouts found in the last {days_back} days.",
                'trend': 'no_data',
                'recommendations': []
            }
        
        # Calculate basic statistics
        total_workouts = workouts.count()
        avg_weight = sum(w.weight for w in workouts) / total_workouts
        avg_reps = sum(w.reps for w in workouts) / total_workouts
        
        # Analyze trend
        trend = self._calculate_trend(workouts)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            exercise, workouts, trend, total_workouts
        )
        
        # Format response
        response = {
            'exercise': exercise,
            'total_workouts': total_workouts,
            'period_days': days_back,
            'average_weight': round(avg_weight, 1),
            'average_reps': round(avg_reps, 1),
            'trend': trend,
            'recommendations': recommendations
        }
        
        # Add trend-specific message
        response['message'] = self._format_trend_message(response)
        
        return response
    
    def _calculate_trend(self, workouts: List[Workout]) -> str:
        """Calculate the trend of weight progression over time."""
        if len(workouts) < 2:
            return 'insufficient_data'
        
        # Get first and last workout weights
        first_weight = workouts.first().weight
        last_weight = workouts.last().weight
        
        # Calculate weight difference
        weight_diff = last_weight - first_weight
        
        if weight_diff > 2.0:  # More than 2kg increase
            return 'increasing'
        elif weight_diff < -2.0:  # More than 2kg decrease
            return 'decreasing'
        else:
            return 'plateaued'
    
    def _generate_recommendations(
        self, 
        exercise: str, 
        workouts: List[Workout], 
        trend: str, 
        total_workouts: int
    ) -> List[str]:
        """Generate actionable recommendations based on analysis."""
        recommendations = []
        
        if trend == 'increasing':
            recommendations.append(
                f"Great progress! {exercise} weight is increasing. "
                "Keep adding weight gradually when you can complete "
                "all sets with good form."
            )
        elif trend == 'plateaued':
            recommendations.append(
                f"{exercise} has plateaued. Consider: "
                "1) Adding one more set, "
                "2) Increasing frequency to 2-3 times per week, "
                "3) Adding accessory exercises."
            )
        elif trend == 'decreasing':
            recommendations.append(
                f"{exercise} weight has decreased. This might indicate: "
                "1) Need for deload week, "
                "2) Recovery issues, "
                "3) Form problems. Focus on technique."
            )
        
        # Add frequency recommendations
        if total_workouts < 3:
            recommendations.append(
                f"Try to do {exercise} at least 2-3 times per week "
                "for consistent progress."
            )
        elif total_workouts > 8:
            recommendations.append(
                f"You're doing {exercise} frequently. "
                "Ensure adequate recovery between sessions."
            )
        
        # Add form reminders
        recommendations.append(
            "Always prioritize proper form over weight. "
            "Consider recording your sets to check technique."
        )
        
        return recommendations
    
    def _format_trend_message(self, analysis: Dict) -> str:
        """Format the analysis into a readable message."""
        exercise = analysis['exercise']
        trend = analysis['trend']
        total_workouts = analysis['total_workouts']
        avg_weight = analysis['average_weight']
        avg_reps = analysis['average_reps']
        
        if trend == 'increasing':
            return (
                f"Your {exercise} is showing good progress! "
                f"Over {analysis['period_days']} days, you've done "
                f"{total_workouts} workouts with an average of "
                f"{avg_weight}kg x{avg_reps} reps. Keep it up!"
            )
        elif trend == 'plateaued':
            return (
                f"Your {exercise} has plateaued at around "
                f"{avg_weight}kg x{avg_reps} reps over "
                f"{total_workouts} workouts in {analysis['period_days']} days. "
                "Time to mix things up!"
            )
        elif trend == 'decreasing':
            return (
                f"Your {exercise} weight has decreased from previous levels. "
                f"Current average: {avg_weight}kg x{avg_reps} reps. "
                "Focus on recovery and form."
            )
        else:
            return (
                f"Analysis for {exercise}: {total_workouts} workouts, "
                f"average {avg_weight}kg x{avg_reps} reps."
            )
    
    def get_recent_workouts(self, exercise: str = None, limit: int = 5) -> List[Workout]:
        """Get recent workouts, optionally filtered by exercise."""
        queryset = Workout.objects.all()
        if exercise:
            queryset = queryset.filter(exercise__iexact=exercise)
        
        return list(queryset.order_by('-date')[:limit])
    
    def get_exercise_summary(self) -> Dict:
        """Get summary of all exercises and their recent activity."""
        exercises = Workout.objects.values_list('exercise', flat=True).distinct()
        summary = {}
        
        for exercise in exercises:
            recent_workouts = self.get_recent_workouts(exercise, limit=3)
            if recent_workouts:
                latest = recent_workouts[0]
                summary[exercise] = {
                    'latest_weight': latest.weight,
                    'latest_reps': latest.reps,
                    'latest_date': latest.date,
                    'total_workouts': Workout.objects.filter(
                        exercise__iexact=exercise
                    ).count()
                }
        
        return summary
