import json
import re
from datetime import datetime
from typing import Dict, Optional, Union
from openai import OpenAI
from django.conf import settings


class WorkoutAIParser:
    """AI-powered parser for converting natural language workout messages to structured data."""
    
    def __init__(self):
        """Initialize the parser with OpenAI client."""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not configured in settings")
        
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    def parse_message(self, message: str) -> Dict:
        """
        Parse a natural language workout message into structured data.
        
        Args:
            message: Natural language message describing workout
            
        Returns:
            Dictionary with parsed workout data or analysis request
        """
        # Check if it's an analysis request
        if self._is_analysis_request(message):
            return self._parse_analysis_request(message)
        
        # Check if it's an update request
        if self._is_update_request(message):
            return self._parse_update_request(message)
        
        # Parse as new workout entry
        return self._parse_workout_entry(message)
    
    def _is_analysis_request(self, message: str) -> bool:
        """Check if message is requesting analysis."""
        analysis_keywords = [
            'how am i doing', 'progress', 'trend', 'analysis',
            'recommendation', 'suggestion', 'how is my', 'am i improving'
        ]
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in analysis_keywords)
    
    def _is_update_request(self, message: str) -> bool:
        """Check if message is requesting an update to existing entry."""
        update_keywords = ['update', 'change', 'correct', 'edit', 'modify']
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in update_keywords)
    
    def _parse_workout_entry(self, message: str) -> Dict:
        """Parse a new workout entry message."""
        prompt = f"""
        Parse this workout message into structured data. Return only a JSON object with these fields:
        - exercise: string (exercise name)
        - weight: float (weight in kg)
        - reps: integer (number of repetitions)
        - feedback: string (user's feedback, can be empty)
        - date: string (ISO format, use current time if not specified)
        
        Message: "{message}"
        
        Example output:
        {{"exercise": "bench press", "weight": 60.0, "reps": 8, "feedback": "felt easy", "date": "2024-01-15T10:30:00"}}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            
            content = response.choices[0].message.content.strip()
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                parsed_data = json.loads(json_match.group())
                
                # Validate required fields
                required_fields = ['exercise', 'weight', 'reps']
                if not all(field in parsed_data for field in required_fields):
                    raise ValueError("Missing required fields in parsed data")
                
                # Additional validation for exercise name
                if not parsed_data['exercise'] or not parsed_data['exercise'].strip():
                    raise ValueError("Exercise name cannot be empty")
                
                # Clean exercise name
                parsed_data['exercise'] = parsed_data['exercise'].strip()
                
                # Set default date if not provided
                if 'date' not in parsed_data:
                    parsed_data['date'] = datetime.now().isoformat()
                
                return {
                    'type': 'workout_entry',
                    'data': parsed_data
                }
            else:
                raise ValueError("No JSON found in AI response")
                
        except Exception as e:
            return {
                'type': 'error',
                'error': f"Failed to parse workout entry: {str(e)}"
            }
    
    def _parse_analysis_request(self, message: str) -> Dict:
        """Parse an analysis request message."""
        return {
            'type': 'analysis_request',
            'data': {
                'message': message,
                'exercise': self._extract_exercise_from_analysis(message)
            }
        }
    
    def _parse_update_request(self, message: str) -> Dict:
        """Parse an update request message."""
        prompt = f"""
        Parse this update request into structured data. Return only a JSON object with these fields:
        - exercise: string (exercise name)
        - weight: float (new weight in kg)
        - reps: integer (new number of repetitions)
        - feedback: string (new feedback, can be empty)
        - date_reference: string (date reference for the entry to update)
        
        Update message: "{message}"
        
        Example output:
        {{"exercise": "bench press", "weight": 65.0, "reps": 8, "feedback": "felt good", "date_reference": "Aug 29"}}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            
            content = response.choices[0].message.content.strip()
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                parsed_data = json.loads(json_match.group())
                
                return {
                    'type': 'update_request',
                    'data': parsed_data
                }
            else:
                raise ValueError("No JSON found in AI response")
                
        except Exception as e:
            return {
                'type': 'error',
                'error': f"Failed to parse update request: {str(e)}"
            }
    
    def _extract_exercise_from_analysis(self, message: str) -> Optional[str]:
        """Extract exercise name from analysis request."""
        # Simple extraction - look for common exercise patterns
        exercises = [
            'bench press', 'deadlift', 'squat', 'overhead press',
            'barbell row', 'pull up', 'push up', 'dumbbell curl'
        ]
        
        message_lower = message.lower()
        for exercise in exercises:
            if exercise in message_lower:
                return exercise
        
        return None
