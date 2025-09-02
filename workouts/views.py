from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .chat import WorkoutChatAssistant
from .models import Workout


def chat_view(request):
    """Main chat interface view."""
    assistant = WorkoutChatAssistant()
    
    # Get recent workout history
    history = assistant.get_chat_history(limit=20)
    
    context = {
        'history': history,
        'help_message': assistant.get_help_message()
    }
    
    return render(request, 'workouts/chat.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def process_message(request):
    """API endpoint to process user messages."""
    try:
        data = json.loads(request.body)
        message = data.get('message', '').strip()
        
        if not message:
            return JsonResponse({
                'success': False,
                'error': 'Message is required'
            })
        
        # Process the message
        assistant = WorkoutChatAssistant()
        response = assistant.process_message(message)
        
        # Get updated history
        history = assistant.get_chat_history(limit=20)
        
        return JsonResponse({
            'success': True,
            'response': response,
            'history': history
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


def workout_list(request):
    """View to display all workouts."""
    workouts = Workout.objects.exclude(exercise='').exclude(exercise__isnull=True).order_by('-date')
    
    context = {
        'workouts': workouts
    }
    
    return render(request, 'workouts/workout_list.html', context)


def exercise_analysis(request, exercise_name):
    """View to display analysis for a specific exercise."""
    from .analysis import WorkoutAnalyzer
    
    analyzer = WorkoutAnalyzer()
    analysis = analyzer.analyze_exercise_progress(exercise_name)
    
    context = {
        'exercise': exercise_name,
        'analysis': analysis
    }
    
    return render(request, 'workouts/exercise_analysis.html', context)
