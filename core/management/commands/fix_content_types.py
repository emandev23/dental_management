from django.core.management.base import BaseCommand
from django.contrib.contenttypes.models import ContentType
from django.db import connection


class Command(BaseCommand):
    help = 'Fix corrupted content types in the database'

    def handle(self, *args, **options):
        self.stdout.write('🔧 Fixing corrupted content types...')
        
        # Check for null names in content types
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, app_label, model, name 
                FROM django_content_type 
                WHERE name IS NULL OR name = ''
            """)
            corrupted = cursor.fetchall()
            
            if corrupted:
                self.stdout.write(f'Found {len(corrupted)} corrupted content types:')
                for row in corrupted:
                    self.stdout.write(f'  ID: {row[0]}, App: {row[1]}, Model: {row[2]}, Name: {row[3]}')
                
                # Fix the corrupted content types
                for row in corrupted:
                    content_type_id, app_label, model, name = row
                    if app_label == 'auth' and model == 'permission':
                        # Fix the permission content type
                        cursor.execute("""
                            UPDATE django_content_type 
                            SET name = 'permission' 
                            WHERE id = %s
                        """, [content_type_id])
                        self.stdout.write(f'✅ Fixed content type {content_type_id}: auth.permission')
                    else:
                        # For other models, try to set a default name
                        cursor.execute("""
                            UPDATE django_content_type 
                            SET name = %s 
                            WHERE id = %s
                        """, [model, content_type_id])
                        self.stdout.write(f'✅ Fixed content type {content_type_id}: {app_label}.{model}')
                
                self.stdout.write('✅ All corrupted content types have been fixed!')
            else:
                self.stdout.write('✅ No corrupted content types found.')
        
        # Verify the fix
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*) 
                FROM django_content_type 
                WHERE name IS NULL OR name = ''
            """)
            count = cursor.fetchone()[0]
            
            if count == 0:
                self.stdout.write('✅ Verification successful: No null names found.')
            else:
                self.stdout.write(f'❌ Warning: {count} content types still have null names.')
