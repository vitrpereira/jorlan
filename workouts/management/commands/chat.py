from django.core.management.base import BaseCommand
from workouts.chat import WorkoutChatAssistant


class Command(BaseCommand):
    """Django management command for workout chat assistant."""
    
    help = 'Start a chat session with the AI workout assistant'
    
    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument(
            '--demo',
            action='store_true',
            help='Run with demo data'
        )
    
    def handle(self, *args, **options):
        """Handle the command execution."""
        self.stdout.write(
            self.style.SUCCESS(
                '🤖 Welcome to the AI Workout Assistant!\n'
            )
        )
        
        # Initialize the chat assistant
        try:
            assistant = WorkoutChatAssistant()
        except ValueError as e:
            self.stdout.write(
                self.style.ERROR(
                    f'❌ Configuration error: {e}\n'
                    'Please check your .env file and ensure OPENAI_API_KEY is set.'
                )
            )
            return
        
        # Show help message
        self.stdout.write(assistant.get_help_message())
        self.stdout.write('\n' + '='*50 + '\n')
        
        # Run demo if requested
        if options['demo']:
            self._run_demo(assistant)
        
        # Start interactive chat
        self._start_chat(assistant)
    
    def _run_demo(self, assistant):
        """Run a demonstration of the assistant's capabilities."""
        self.stdout.write(
            self.style.WARNING('🎯 Running Demo Mode...\n')
        )
        
        demo_messages = [
            "Bench press 60kg x8, felt easy",
            "Deadlift 100kg x5, hard",
            "Squat 80kg x6, good form",
            "How am I doing on bench press?",
            "Update bench press to 65kg x8",
            "Show me my progress on deadlift"
        ]
        
        for message in demo_messages:
            self.stdout.write(f'👤 You: {message}')
            response = assistant.process_message(message)
            self.stdout.write(f'🤖 Assistant: {response}\n')
        
        self.stdout.write('='*50 + '\n')
    
    def _start_chat(self, assistant):
        """Start the interactive chat session."""
        self.stdout.write(
            self.style.SUCCESS(
                '💬 Start chatting! Type "quit" to exit, "help" for help.\n'
            )
        )
        
        while True:
            try:
                # Get user input
                user_input = input('👤 You: ').strip()
                
                # Check for exit command
                if user_input.lower() in ['quit', 'exit', 'q']:
                    self.stdout.write(
                        self.style.SUCCESS('👋 Goodbye! Keep up the great work!')
                    )
                    break
                
                # Check for help command
                if user_input.lower() == 'help':
                    self.stdout.write(assistant.get_help_message())
                    continue
                
                # Check for history command
                if user_input.lower() == 'history':
                    history = assistant.get_chat_history()
                    if history:
                        self.stdout.write('\n📚 Recent Workouts:')
                        for workout in history:
                            self.stdout.write(
                                f'• {workout["exercise"]}: {workout["weight"]}kg '
                                f'x{workout["reps"]} on {workout["date"]}'
                            )
                    else:
                        self.stdout.write('No workouts logged yet.')
                    continue
                
                # Check for summary command
                if user_input.lower() == 'summary':
                    summary = assistant.analyzer.get_exercise_summary()
                    if summary:
                        self.stdout.write('\n📊 Exercise Summary:')
                        for ex, data in summary.items():
                            self.stdout.write(
                                f'• {ex}: {data["latest_weight"]}kg '
                                f'x{data["latest_reps"]} '
                                f'({data["total_workouts"]} total)'
                            )
                    else:
                        self.stdout.write('No workouts logged yet.')
                    continue
                
                # Skip empty input
                if not user_input:
                    continue
                
                # Process the message
                response = assistant.process_message(user_input)
                
                # Display response
                self.stdout.write(f'🤖 Assistant: {response}\n')
                
            except KeyboardInterrupt:
                self.stdout.write(
                    self.style.SUCCESS('\n👋 Goodbye! Keep up the great work!')
                )
                break
            except EOFError:
                self.stdout.write(
                    self.style.SUCCESS('\n👋 Goodbye! Keep up the great work!')
                )
                break
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'❌ Error: {str(e)}')
                )
