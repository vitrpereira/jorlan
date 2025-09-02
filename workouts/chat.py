from datetime import datetime
from typing import Dict, List, Optional
from .ai_parser import WorkoutAIParser
from .analysis import WorkoutAnalyzer
from .models import Workout


class WorkoutChatAssistant:
    """Main chat assistant that coordinates AI parsing, storage, and analysis."""
    
    def __init__(self):
        """Initialize the chat assistant."""
        self.parser = WorkoutAIParser()
        self.analyzer = WorkoutAnalyzer()
    
    def process_message(self, message: str) -> str:
        """
        Process a user message and return an appropriate response.
        
        Args:
            message: User's natural language message
            
        Returns:
            Assistant's response message
        """
        try:
            # Parse the message using AI
            parsed = self.parser.parse_message(message)
            
            if parsed['type'] == 'error':
                return f"Sorry, I couldn't understand that. Error: {parsed['error']}"
            
            elif parsed['type'] == 'workout_entry':
                return self._handle_workout_entry(parsed['data'])
            
            elif parsed['type'] == 'analysis_request':
                return self._handle_analysis_request(parsed['data'])
            
            elif parsed['type'] == 'update_request':
                return self._handle_update_request(parsed['data'])
            
            else:
                return "I'm not sure how to handle that message. Try describing a workout or asking for analysis."
                
        except Exception as e:
            return f"Sorry, something went wrong: {str(e)}"
    
    def _handle_workout_entry(self, data: Dict) -> str:
        """Handle a new workout entry."""
        try:
            # Parse the date
            if 'date' in data and data['date']:
                if isinstance(data['date'], str):
                    workout_date = datetime.fromisoformat(data['date'])
                else:
                    workout_date = data['date']
            else:
                workout_date = datetime.now()
            
            # Additional validation before saving
            if not data['exercise'] or not data['exercise'].strip():
                raise ValueError("Exercise name cannot be empty")
            
            if data['weight'] <= 0:
                raise ValueError("Weight must be greater than 0")
            
            if data['reps'] <= 0:
                raise ValueError("Reps must be greater than 0")
            
            # Create and save the workout
            workout = Workout.objects.create(
                exercise=data['exercise'].strip(),
                weight=data['weight'],
                reps=data['reps'],
                feedback=data.get('feedback', ''),
                date=workout_date.replace(tzinfo=None) if workout_date.tzinfo else workout_date
            )
            
            # Return confirmation message
            response = (
                f"✅ Logged: {workout.exercise} - {workout.weight}kg x{workout.reps} "
                f"on {workout.get_formatted_date()}"
            )
            
            if workout.feedback:
                response += f"\nFeedback: {workout.feedback}"
            
            return response
            
        except Exception as e:
            return f"Failed to save workout: {str(e)}"
    
    def _handle_analysis_request(self, data: Dict) -> str:
        """Handle an analysis request."""
        message = data['message']
        exercise = data.get('exercise')
        
        if not exercise:
            # Try to extract exercise from the message
            exercise = self._extract_exercise_from_message(message)
        
        if exercise:
            # Analyze specific exercise
            analysis = self.analyzer.analyze_exercise_progress(exercise)
            response = analysis['message'] + "\n\n"
            
            if analysis['recommendations']:
                response += "💡 Recommendations:\n"
                for i, rec in enumerate(analysis['recommendations'], 1):
                    response += f"{i}. {rec}\n"
            
            return response
        else:
            # General summary
            summary = self.analyzer.get_exercise_summary()
            if summary:
                response = "📊 Your workout summary:\n\n"
                for ex, data in summary.items():
                    response += (
                        f"• {ex}: {data['latest_weight']}kg x{data['latest_reps']} "
                        f"({data['total_workouts']} total workouts)\n"
                    )
                return response
            else:
                return "No workouts found yet. Start by logging some workouts!"
    
    def _handle_update_request(self, data: Dict) -> str:
        """Handle an update request for an existing workout."""
        exercise = data['exercise']
        new_weight = data['weight']
        new_reps = data['reps']
        new_feedback = data.get('feedback', '')
        date_reference = data.get('date_reference', '')
        
        # Try to find the workout to update
        # This is a simplified approach - in practice, you might want more sophisticated date parsing
        workouts = Workout.objects.filter(
            exercise__iexact=exercise
        ).order_by('-date')
        
        if not workouts.exists():
            return f"No {exercise} workouts found to update."
        
        # For now, update the most recent workout
        # In a real implementation, you'd want better date matching
        workout_to_update = workouts.first()
        
        old_weight = workout_to_update.weight
        old_reps = workout_to_update.reps
        
        # Update the workout
        workout_to_update.weight = new_weight
        workout_to_update.reps = new_reps
        workout_to_update.feedback = new_feedback
        workout_to_update.save()
        
        return (
            f"✅ Updated {exercise} workout from {old_weight}kg x{old_reps} "
            f"to {new_weight}kg x{new_reps} on {workout_to_update.get_formatted_date()}"
        )
    
    def _extract_exercise_from_message(self, message: str) -> Optional[str]:
        """Extract exercise name from a general message."""
        # Simple keyword matching
        exercises = [
            'bench press', 'deadlift', 'squat', 'overhead press',
            'barbell row', 'pull up', 'push up', 'dumbbell curl'
        ]
        
        message_lower = message.lower()
        for exercise in exercises:
            if exercise in message_lower:
                return exercise
        
        return None
    
    def get_chat_history(self, limit: int = 10) -> List[Dict]:
        """Get recent workout history for display."""
        recent_workouts = Workout.objects.all().order_by('-date')[:limit]
        
        history = []
        for workout in recent_workouts:
            history.append({
                'id': workout.id,
                'exercise': workout.exercise,
                'weight': workout.weight,
                'reps': workout.reps,
                'feedback': workout.feedback,
                'date': workout.get_formatted_date()
            })
        
        return history
    
    def get_help_message(self) -> str:
        """Return help information for the user."""
        return """
🤖 **Workout Assistant Help**

**Log a workout:**
• "Bench press 60kg x8, felt easy"
• "Deadlift 100kg x5, hard"
• "Squat 80kg x6"

**Ask for analysis:**
• "How am I doing on bench press?"
• "Show me my progress on deadlift"
• "Analyze my squat performance"

**Update a workout:**
• "Update bench press to 65kg x8"
• "Change deadlift to 105kg x5"

**Other commands:**
• "help" - Show this message
• "history" - Show recent workouts
• "summary" - Show exercise summary

Start by logging a workout!
        """.strip()
