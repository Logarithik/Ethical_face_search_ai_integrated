# Project Documentation: Ethical Face Search & Privacy Alert System

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Features](#features)
4. [Installation](#installation)
5. [Usage](#usage)
6. [API Reference](#api-reference)
7. [Database Schema](#database-schema)
8. [Security](#security)
9. [Testing](#testing)
10. [Deployment](#deployment)

---

## System Overview

### Purpose
The Ethical Face Search & Privacy Alert System is a web-based application designed to help users:
- Discover where their photos appear online
- Protect their digital privacy
- Request removal of photos from websites
- Monitor their online presence

### Technology Stack
- **Backend**: Flask (Python 3.8+)
- **Database**: SQLite
- **Face Detection**: OpenCV
- **Image Processing**: Pillow, NumPy
- **Frontend**: HTML5, CSS3, Jinja2 Templates
- **Security**: Werkzeug, hashlib

---

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Web Browser                          │
│                  (User Interface)                        │
└────────────────────┬────────────────────────────────────┘
                     │
                     │ HTTP/HTTPS
                     │
┌────────────────────▼────────────────────────────────────┐
│                   Flask Application                      │
│  ┌─────────────┬──────────────┬─────────────────────┐  │
│  │   Routes    │  Templates   │   Static Files      │  │
│  │  (app.py)   │   (HTML)     │   (CSS/Images)      │  │
│  └─────────────┴──────────────┴─────────────────────┘  │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
        ▼            ▼            ▼
   ┌────────┐  ┌─────────┐  ┌──────────┐
   │SQLite  │  │ OpenCV  │  │  Pillow  │
   │  DB    │  │Face Det │  │  Image   │
   └────────┘  └─────────┘  └──────────┘
```

### Component Diagram

```
User Interface Layer
├── Templates (Jinja2)
│   ├── Base Template
│   ├── Authentication Pages
│   ├── Dashboard
│   ├── Photo Management
│   └── Privacy Management

Application Layer
├── Route Handlers
│   ├── Authentication
│   ├── Photo Upload
│   ├── Search Functions
│   └── Privacy Requests
├── Business Logic
│   ├── Face Detection
│   ├── Image Hashing
│   └── Alert System

Data Layer
├── Database Models
│   ├── Users
│   ├── Photos
│   ├── Matches
│   ├── Requests
│   └── Alerts
└── File Storage
    └── Uploaded Photos
```

---

## Features

### 1. User Authentication
- **Registration**: New user account creation
- **Login**: Secure authentication
- **Session Management**: Persistent login sessions
- **Logout**: Secure session termination

### 2. Photo Management
- **Upload**: Multi-format image upload (PNG, JPG, JPEG, GIF)
- **Validation**: File type and size validation
- **Face Detection**: Automatic face detection using OpenCV
- **Storage**: Secure file storage with unique naming

### 3. Image Search (Simulated)
- **Reverse Search**: Find similar images online
- **Similarity Scoring**: Percentage-based match confidence
- **Results Display**: Organized match presentation
- **Source Tracking**: URL and metadata storage

### 4. Privacy Protection
- **Removal Requests**: Submit takedown requests
- **Status Tracking**: Monitor request progress
- **Request History**: View all past requests
- **Automated Alerts**: Notifications for actions

### 5. Alert System
- **Real-time Notifications**: Instant alerts for activities
- **Alert Types**: Upload, Search, Request, Error
- **Alert History**: Complete notification log
- **Read Tracking**: Mark alerts as read

### 6. Dashboard
- **Statistics**: Quick overview of activity
- **Recent Photos**: Latest uploads
- **Recent Alerts**: Latest notifications
- **Quick Actions**: Fast access to features

---

## Installation

### Prerequisites
```bash
# Required
- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

# Optional but Recommended
- Git (for version control)
```

### Step-by-Step Installation

#### 1. Download/Clone Project
```bash
# Using Git
git clone <repository-url>
cd ethical_face_search

# Or extract ZIP and navigate
cd ethical_face_search
```

#### 2. Automated Setup
```bash
# Run setup script
python setup.py
```

#### 3. Manual Setup
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### 4. Run Application
```bash
python app.py
```

#### 5. Access Application
```
Open browser: http://127.0.0.1:5000
```

---

## Usage

### Basic Workflow

#### 1. Account Creation
```
1. Navigate to homepage
2. Click "Get Started Free"
3. Fill registration form:
   - Username (min 3 characters)
   - Email (valid format)
   - Password (min 6 characters)
4. Submit form
5. Redirect to login
```

#### 2. Photo Upload
```
1. Login to account
2. Navigate to "Upload Photo"
3. Select image file
4. System validates:
   - File type (PNG/JPG/JPEG/GIF)
   - File size (max 16MB)
   - Face detection
5. Photo saved if valid
```

#### 3. Search for Matches
```
1. Go to Dashboard
2. Click "Search" on photo
3. System generates demo results
4. View matches with similarity scores
```

#### 4. Privacy Requests
```
1. View matches for photo
2. Click "Request Removal"
3. Request submitted to system
4. Track in "Privacy Requests"
```

---

## API Reference

### Route Structure

#### Public Routes (No Authentication Required)

**GET /**
- Description: Home page
- Returns: Index template
- Template: `index.html`

**GET/POST /register**
- Description: User registration
- Methods: GET (form), POST (submit)
- Form Data:
  - `username`: string (required)
  - `email`: string (required)
  - `password`: string (required, min 6 chars)
- Returns: Registration form or redirect to login
- Template: `register.html`

**GET/POST /login**
- Description: User login
- Methods: GET (form), POST (submit)
- Form Data:
  - `username`: string (required)
  - `password`: string (required)
- Returns: Login form or redirect to dashboard
- Template: `login.html`

#### Protected Routes (Authentication Required)

**GET /dashboard**
- Description: User dashboard
- Authentication: Required
- Returns: Dashboard with statistics
- Template: `dashboard.html`
- Data:
  - `total_photos`: int
  - `total_matches`: int
  - `pending_requests`: int
  - `photos`: list
  - `alerts`: list

**GET/POST /upload**
- Description: Photo upload
- Authentication: Required
- Methods: GET (form), POST (submit)
- Form Data:
  - `photo`: file (PNG/JPG/JPEG/GIF, max 16MB)
- Returns: Upload form or redirect to dashboard
- Template: `upload.html`

**GET /search/<photo_id>**
- Description: Search for photo matches
- Authentication: Required
- Parameters:
  - `photo_id`: int (URL parameter)
- Returns: Redirect to matches page
- Side Effects: Creates demo match records

**GET /matches/<photo_id>**
- Description: View photo matches
- Authentication: Required
- Parameters:
  - `photo_id`: int (URL parameter)
- Returns: Matches display
- Template: `matches.html`
- Data:
  - `photo`: object
  - `matches`: list

**GET /request_removal/<match_id>**
- Description: Request photo removal
- Authentication: Required
- Parameters:
  - `match_id`: int (URL parameter)
- Returns: Redirect to privacy requests
- Side Effects: Creates removal request

**GET /privacy_requests**
- Description: View all privacy requests
- Authentication: Required
- Returns: Privacy requests list
- Template: `privacy_requests.html`
- Data:
  - `requests`: list

**GET /alerts**
- Description: View all alerts
- Authentication: Required
- Returns: Alerts list
- Template: `alerts.html`
- Data:
  - `alerts`: list
- Side Effects: Marks alerts as read

**GET /logout**
- Description: User logout
- Authentication: Required
- Returns: Redirect to home
- Side Effects: Clears session

---

## Database Schema

### Tables and Relationships

```sql
-- Users Table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User Photos Table
CREATE TABLE user_photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    photo_path TEXT NOT NULL,
    photo_hash TEXT NOT NULL,
    face_encoding TEXT,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Found Matches Table
CREATE TABLE found_matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_photo_id INTEGER NOT NULL,
    source_url TEXT NOT NULL,
    similarity_score REAL,
    found_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'pending',
    FOREIGN KEY (user_photo_id) REFERENCES user_photos(id)
);

-- Privacy Requests Table
CREATE TABLE privacy_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id INTEGER NOT NULL,
    request_type TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (match_id) REFERENCES found_matches(id)
);

-- Alerts Table
CREATE TABLE alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    message TEXT NOT NULL,
    alert_type TEXT NOT NULL,
    is_read INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### Relationship Diagram

```
users (1) ──────────── (*) user_photos
                           │
                           │ (1)
                           │
                           │
                      (*) │
                    found_matches (1) ───── (*) privacy_requests
                    
users (1) ──────────── (*) alerts
```

---

## Security

### Implemented Security Measures

1. **Password Security**
   - SHA-256 hashing
   - No plaintext storage
   - Secure comparison

2. **Session Management**
   - Server-side sessions
   - Secure secret key
   - Automatic timeout

3. **File Upload Security**
   - File type validation
   - Size restrictions (16MB)
   - Filename sanitization
   - Secure file storage

4. **SQL Injection Prevention**
   - Parameterized queries
   - No string concatenation
   - SQLite protection

5. **Input Validation**
   - Required field checking
   - Type validation
   - Length restrictions

### Security Recommendations for Production

1. **Use bcrypt for passwords**
   ```python
   from flask_bcrypt import Bcrypt
   bcrypt = Bcrypt(app)
   hashed = bcrypt.generate_password_hash(password)
   ```

2. **Environment variables for secrets**
   ```python
   import os
   app.secret_key = os.environ.get('SECRET_KEY')
   ```

3. **HTTPS in production**
   - Use SSL/TLS certificates
   - Redirect HTTP to HTTPS

4. **Rate limiting**
   ```python
   from flask_limiter import Limiter
   limiter = Limiter(app)
   ```

5. **CSRF protection**
   ```python
   from flask_wtf.csrf import CSRFProtect
   csrf = CSRFProtect(app)
   ```

---

## Testing

### Manual Testing Checklist

#### Registration
- [ ] Valid registration works
- [ ] Duplicate username rejected
- [ ] Duplicate email rejected
- [ ] Short password rejected
- [ ] Empty fields rejected

#### Login
- [ ] Valid credentials work
- [ ] Invalid credentials rejected
- [ ] Session persists across pages
- [ ] Logout clears session

#### Photo Upload
- [ ] Valid image uploads
- [ ] Invalid file type rejected
- [ ] Large file rejected (>16MB)
- [ ] No face detected rejected
- [ ] Alert created on upload

#### Search & Matches
- [ ] Search creates demo results
- [ ] Matches display correctly
- [ ] Similarity scores shown
- [ ] URLs clickable

#### Privacy Requests
- [ ] Removal request created
- [ ] Duplicate request prevented
- [ ] Status tracking works
- [ ] Alert created on request

#### Alerts
- [ ] Alerts display correctly
- [ ] Marking as read works
- [ ] Alert types correct

---

## Deployment

### Production Deployment Checklist

1. **Environment Setup**
   - [ ] Production server configured
   - [ ] Python 3.8+ installed
   - [ ] Virtual environment created

2. **Security Configuration**
   - [ ] Change secret key
   - [ ] Use environment variables
   - [ ] Enable HTTPS
   - [ ] Configure firewall

3. **Database**
   - [ ] Consider PostgreSQL/MySQL
   - [ ] Set up backups
   - [ ] Configure connection pooling

4. **Application Server**
   - [ ] Use Gunicorn/uWSGI
   - [ ] Configure workers
   - [ ] Set up logging

5. **Web Server**
   - [ ] Nginx/Apache reverse proxy
   - [ ] Static file serving
   - [ ] SSL certificate

6. **Monitoring**
   - [ ] Set up logging
   - [ ] Error tracking
   - [ ] Performance monitoring

### Example Gunicorn Command
```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Example Nginx Configuration
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location /static {
        alias /path/to/static;
    }
}
```

---

## Conclusion

This documentation provides a comprehensive guide to understanding, installing, using, and deploying the Ethical Face Search & Privacy Alert System. For questions or issues, refer to the troubleshooting section in README.md or review the code comments.

**Remember**: This is an educational/demonstration project. For production use, implement all recommended security measures and integrate with real APIs.
