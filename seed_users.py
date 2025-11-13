#!/usr/bin/env python3
"""
Seed script to create initial test users for Health Analyzer
Creates the first test user with credentials: student@example.com / Test@1234
"""

import os
import sys
from datetime import datetime

# Add auth directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'auth'))

try:
    from auth.auth import AuthManager
    from auth.storage import UserDatabase
except ImportError as e:
    print(f"Error importing authentication modules: {e}")
    print("Make sure the auth module is properly installed.")
    sys.exit(1)


def create_test_users():
    """Create initial test users"""
    print("🌱 Setting up Health Analyzer user database...")
    
    # Initialize the authentication manager
    auth_manager = AuthManager()
    user_db = UserDatabase()
    
    # Check if database is empty
    user_count = user_db.get_user_count()
    
    if user_count > 0:
        print(f"✅ Database already has {user_count} user(s).")
        
        # Check if test user exists
        test_user = user_db.get_user_by_email("student@example.com")
        if test_user:
            print("✅ Test user (student@example.com) already exists.")
            return True
        else:
            print("⚠️  Test user not found, creating...")
    
    # Create test users
    test_users = [
        {
            "username": "student",
            "email": "student@example.com",
            "password": "Test@1234",
            "confirm_password": "Test@1234"
        },
        {
            "username": "demo_user",
            "email": "demo@healthanalyzer.com",
            "password": "Demo@2024",
            "confirm_password": "Demo@2024"
        },
        {
            "username": "testuser",
            "email": "test@example.com",
            "password": "TestPass@123",
            "confirm_password": "TestPass@123"
        }
    ]
    
    created_users = []
    
    for user_data in test_users:
        print(f"Creating user: {user_data['email']}")
        
        result = auth_manager.signup(
            username=user_data["username"],
            email=user_data["email"],
            password=user_data["password"],
            confirm_password=user_data["confirm_password"]
        )
        
        if result["success"]:
            print(f"  ✅ Successfully created user: {user_data['username']}")
            created_users.append(user_data)
        else:
            if "already exists" in result["error"].lower():
                print(f"  ⚠️  User {user_data['email']} already exists, skipping...")
            else:
                print(f"  ❌ Failed to create user {user_data['email']}: {result['error']}")
    
    return len(created_users) > 0


def verify_database_setup():
    """Verify that the database is set up correctly"""
    print("\\n🔍 Verifying database setup...")
    
    try:
        user_db = UserDatabase()
        
        # Check total users
        total_users = user_db.get_user_count()
        print(f"  📊 Total users in database: {total_users}")
        
        # Verify test user
        test_user = user_db.get_user_by_email("student@example.com")
        if test_user:
            print(f"  ✅ Test user found: {test_user['username']} ({test_user['email']})")
            print(f"  📅 Created: {test_user['created_at']}")
            return True
        else:
            print("  ❌ Test user not found!")
            return False
            
    except Exception as e:
        print(f"  ❌ Database verification failed: {str(e)}")
        return False


def display_credentials():
    """Display the test user credentials"""
    print("\\n" + "="*60)
    print("🔑 TEST USER CREDENTIALS")
    print("="*60)
    print()
    print("Primary Test User:")
    print("  📧 Email:    student@example.com")
    print("  🔒 Password: Test@1234")
    print()
    print("Additional Test Users:")
    print("  📧 Email:    demo@healthanalyzer.com")
    print("  🔒 Password: Demo@2024")
    print()
    print("  📧 Email:    test@example.com")  
    print("  🔒 Password: TestPass@123")
    print()
    print("⚠️  IMPORTANT: Change these passwords in production!")
    print("="*60)


def main():
    """Main function to run the seeding process"""
    print("🏥 Health Analyzer - User Database Setup")
    print("="*50)
    
    try:
        # Create test users
        success = create_test_users()
        
        # Verify setup
        verification_success = verify_database_setup()
        
        if success and verification_success:
            print("\\n✅ Database setup completed successfully!")
            display_credentials()
            print("\\n🚀 You can now run the Health Analyzer with:")
            print("   streamlit run app.py")
            
        elif verification_success:
            print("\\n✅ Database is already set up correctly!")
            display_credentials()
            print("\\n🚀 You can now run the Health Analyzer with:")
            print("   streamlit run app.py")
            
        else:
            print("\\n❌ Database setup encountered issues!")
            return 1
            
    except Exception as e:
        print(f"\\n❌ Setup failed with error: {str(e)}")
        print("\\nTroubleshooting tips:")
        print("1. Make sure you have the required dependencies installed:")
        print("   pip install bcrypt")
        print("2. Ensure the auth module is in the correct directory")
        print("3. Check file permissions in the current directory")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
