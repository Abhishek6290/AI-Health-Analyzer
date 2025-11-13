# 🔐 Authentication System - Health Analyzer

## Overview

The Health Analyzer now includes a comprehensive user authentication system that provides secure access control to the application. This guide covers setup, usage, and security features.

## 🚀 Quick Setup

### 1. Install Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 2. Database Setup

```bash
# Run the database seeding script
python3 seed_users.py
```

This creates:
- `users.db` - SQLite database with user and session tables
- Test user accounts for immediate testing

### 3. Run the Application

```bash
streamlit run app.py
```

## 🔑 Test Credentials

Use these accounts to test the authentication system:

| Email | Password | User Type |
|-------|----------|-----------|
| `student@example.com` | `Test@1234` | Primary test user |
| `demo@healthanalyzer.com` | `Demo@2024` | Demo account |
| `test@example.com` | `TestPass@123` | Additional test |

⚠️ **Important**: Change these passwords in production!

## 🛡️ Security Features

### Password Security
- **Bcrypt Hashing**: All passwords are encrypted using bcrypt with salt
- **Strong Password Policy**: Enforced requirements for secure passwords
- **No Plaintext Storage**: Passwords are never stored in plain text

### Session Management
- **Secure Tokens**: Random 32-byte URL-safe session tokens
- **Automatic Expiry**: Sessions expire after 24 hours
- **Session Validation**: Database validation on every request
- **Clean Logout**: Complete session cleanup on logout

### Input Validation
- **Email Format**: Proper email validation using regex
- **Username Uniqueness**: Prevents duplicate usernames and emails
- **SQL Injection Protection**: Parameterized queries prevent attacks
- **XSS Prevention**: Input sanitization and validation

## 🔒 Password Requirements

For security, all passwords must contain:
- ✅ At least 8 characters
- ✅ One uppercase letter (A-Z)
- ✅ One lowercase letter (a-z)
- ✅ One number (0-9)
- ✅ One special character (!@#$%^&*(),.?":{}|<>)

## 📚 Usage Guide

### Creating a New Account
1. Click "Need an account? Sign up" on the login form
2. Fill in username, email, password, and confirmation
3. Ensure password meets security requirements
4. Click "Create Account"
5. Login with your new credentials

### Logging In
1. Enter your email or username
2. Enter your password
3. Click "Login"
4. You'll be redirected to the main application

### Logging Out
- Click the "🚪 Logout" button in the sidebar
- All session data will be cleared
- You'll be redirected to the login screen

## 🏗️ Architecture

### Database Schema

**users table:**
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**user_sessions table:**
```sql
CREATE TABLE user_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    session_token TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### Authentication Flow
1. **Login**: User provides credentials → Password verified → Session created → Token stored
2. **Request**: Each page load → Token validated → User data retrieved → Access granted
3. **Logout**: Session token invalidated → Local session cleared → Redirect to login

## 🔧 Configuration

### Session Settings
- **Expiry Time**: 24 hours (configurable in `storage.py`)
- **Token Length**: 32 bytes URL-safe
- **Database Path**: `users.db` (configurable in `AuthManager`)

### Security Settings
- **Bcrypt Rounds**: Default (automatically chosen by bcrypt)
- **Session Cleanup**: Automatic cleanup of expired sessions
- **Password Policy**: Enforced in `auth.py`

## 🛠️ Troubleshooting

### Common Issues

**1. Module Import Errors**
```bash
# Make sure you're in the virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

**2. Database Permission Errors**
```bash
# Check write permissions in the project directory
ls -la users.db
chmod 666 users.db  # If needed
```

**3. Login Issues**
- Verify test credentials are correct
- Check if `users.db` exists and has data
- Run `python3 seed_users.py` again if needed

**4. Session Problems**
- Clear browser cache/cookies
- Restart the Streamlit application
- Check database session records

### Database Verification
```bash
# Check if users exist
sqlite3 users.db "SELECT username, email FROM users;"

# Check active sessions
sqlite3 users.db "SELECT user_id, is_active FROM user_sessions WHERE is_active = 1;"
```

## 🔍 Development

### Adding New Authentication Features

1. **Modify Database Schema** in `auth/storage.py`
2. **Update Authentication Logic** in `auth/auth.py`
3. **Test with Seed Script** using `seed_users.py`

### Testing Authentication
```bash
# Re-run seed script to reset database
python3 seed_users.py

# Test with different browsers/incognito mode
# Verify session persistence across page reloads
```

## 🚨 Security Best Practices

### For Production Deployment

1. **Change Default Credentials**
   - Delete or change all test user passwords
   - Use environment variables for sensitive data

2. **Database Security**
   - Use proper file permissions (600)
   - Consider database encryption
   - Regular backups

3. **Session Security**
   - Use HTTPS in production
   - Consider shorter session expiry
   - Implement session monitoring

4. **Password Policy**
   - Consider stronger requirements
   - Implement password history
   - Add account lockout after failed attempts

## 📞 Support

For authentication-related issues:
1. Check this documentation first
2. Verify your setup matches the requirements
3. Test with provided credentials
4. Check the main README.md for general setup

---

**Built with security in mind** 🔒  
*Authentication system implements industry-standard security practices*
