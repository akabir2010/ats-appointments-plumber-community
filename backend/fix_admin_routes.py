"""
Script to update admin_routes.py to use token-based authentication
This will remove password checks and add @token_required decorators
"""
import re

# Read the file
with open('routes/admin_routes.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern to find route definitions with password checks
# We'll process each route function individually

# Find all function definitions
route_pattern = r'(@admin_bp\.route\([^\)]+\))\s*\ndef\s+(\w+)\('

matches = list(re.finditer(route_pattern, content))
print(f"Found {len(matches)} routes")

# Create backup
with open('routes/admin_routes.py.backup', 'w', encoding='utf-8') as f:
    f.write(content)
print("Backup created: admin_routes.py.backup")

# Routes that already have @token_required (skip these)
updated_routes = ['create_plumber_schedule', 'get_all_schedules']

# Process the content
lines = content.split('\n')
new_lines = []
i = 0

while i < len(lines):
    line = lines[i]
    
    # Check if this is a route decorator
    if '@admin_bp.route(' in line:
        route_line = line
        i += 1
        
        # Check if next line is already @token_required
        if i < len(lines) and '@token_required' in lines[i]:
            new_lines.append(route_line)
            i -= 1  # Will be re-added in normal flow
        # Check if next line is function def
        elif i < len(lines) and lines[i].startswith('def '):
            func_line = lines[i]
            func_name = func_line.split('(')[0].replace('def ', '').strip()
            
            if func_name not in updated_routes:
                # Add @token_required decorator
                new_lines.append(route_line)
                new_lines.append('@token_required')
                
                # Update function signature to include current_user parameter
                if 'current_user' not in func_line:
                    func_line = func_line.replace('():', '(current_user):')
                    if '(' in func_line and ')' in func_line:
                        # Has parameters, add current_user as first
                        parts = func_line.split('(', 1)
                        if parts[1].startswith('):'):
                            func_line = parts[0] + '(current_user):'
                        else:
                            # Insert current_user as first parameter
                            rest = parts[1]
                            func_line = parts[0] + '(current_user, ' + rest
                
                new_lines.append(func_line)
                print(f"Updated: {func_name}")
                i += 1
                continue
            else:
                new_lines.append(route_line)
                i -= 1
        else:
            new_lines.append(route_line)
            i -= 1
    # Remove password check lines
    elif 'password = data.get(' in line or 'password = request.args.get(' in line or 'password = request.get_json()' in line:
        # Skip this line and the next if check
        print(f"Removing password check at line {i + 1}")
        i += 1
        # Skip the check_admin_password if block
        if i < len(lines) and 'check_admin_password' in lines[i]:
            i += 1
            # Skip the return statement
            if i < len(lines) and 'return jsonify' in lines[i]:
                i += 1
        continue
    elif 'check_admin_password' in line:
        # Skip password check lines
        print(f"Removing password check at line {i + 1}")
        i += 1
        if i < len(lines) and 'return jsonify' in lines[i] and 'Unauthorized' in lines[i]:
            i += 1
        continue
    elif "admin_password" in line and ("data.get" in line or "request" in line):
        print(f"Removing admin_password extraction at line {i + 1}")
        i += 1
        continue
    else:
        new_lines.append(line)
    
    i += 1

# Write the updated content
new_content = '\n'.join(new_lines)

with open('routes/admin_routes.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("\n✓ admin_routes.py has been updated!")
print("✓ Backup saved as admin_routes.py.backup")
print("\nNext steps:")
print("1. Review the changes")
print("2. Restart the backend server")
print("3. Test the login flow")
