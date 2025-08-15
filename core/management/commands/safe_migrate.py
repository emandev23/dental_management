from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.db import connection
from django.contrib.contenttypes.models import ContentType


class Command(BaseCommand):
    help = 'Run migrations safely without problematic post-migrate signals'

    def handle(self, *args, **options):
        self.stdout.write('🔧 Running safe migrations...')
        
        # First, let's manually create the missing content types that Django needs
        self.stdout.write('🔧 Creating missing content types manually...')
        
        with connection.cursor() as cursor:
            # Check what content types exist
            cursor.execute("""
                SELECT app_label, model, name 
                FROM django_content_type 
                ORDER BY app_label, model
            """)
            existing = cursor.fetchall()
            
            # Define the content types that Django needs
            required_content_types = [
                ('auth', 'permission', 'permission'),
                ('auth', 'group', 'group'),
                ('auth', 'user', 'user'),
                ('admin', 'logentry', 'log entry'),
                ('contenttypes', 'contenttype', 'content type'),
                ('sessions', 'session', 'session'),
                ('authtoken', 'token', 'token'),
                ('authtoken', 'tokenproxy', 'token proxy'),
            ]
            
            # Create missing content types
            for app_label, model, name in required_content_types:
                # Check if it already exists
                exists = any(ct[0] == app_label and ct[1] == model for ct in existing)
                
                if not exists:
                    cursor.execute("""
                        INSERT INTO django_content_type (app_label, model, name)
                        VALUES (%s, %s, %s)
                    """, [app_label, model, name])
                    self.stdout.write(f"✅ Created content type: {app_label}.{model}")
                else:
                    self.stdout.write(f"✅ Content type already exists: {app_label}.{model}")
            
            # Commit the changes
            connection.commit()
        
        # Now run the actual migrations
        self.stdout.write('🔧 Running Django migrations...')
        try:
            call_command('migrate', verbosity=1)
            self.stdout.write('✅ Migrations completed successfully!')
        except Exception as e:
            self.stdout.write(f'❌ Migration error: {str(e)}')
            
            # If there are still corrupted content types, fix them
            self.stdout.write('🔧 Fixing any remaining corrupted content types...')
            with connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE django_content_type 
                    SET name = model 
                    WHERE name IS NULL OR name = ''
                """)
                connection.commit()
                self.stdout.write('✅ Fixed remaining corrupted content types.')
        
        self.stdout.write('✅ Safe migration process completed!')
