# Ethical Face Search & Privacy Alert System

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8.1-red.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

A privacy-focused web application that helps users discover where their photos appear online and request removal from websites. Built with Flask, OpenCV, and modern web technologies.

## 🌟 Features

### Core Functionality
- **Face Detection**: Advanced face detection using OpenCV Haar Cascade
- **Photo Upload**: Secure photo upload with validation
- **Reverse Image Search**: Find where your photos appear online (simulated)
- **Privacy Requests**: Request removal of photos from websites
- **Real-time Alerts**: Get notified about matches and privacy actions
- **Dashboard**: Track statistics and manage your photos

### Security Features
- Password hashing with SHA-256
- Secure session management
- File upload validation
- SQL injection protection
- CSRF protection (Flask built-in)

## 📋 Requirements

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

## 🚀 Installation

### 1. Clone or Download the Project

```bash
# If you have git
git clone <repository-url>
cd ethical_face_search

# Or simply extract the ZIP file and navigate to the folder
cd ethical_face_search
```

### 2. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

The application will be available at: **http://127.0.0.1:5000**

## 📁 Project Structure

```
ethical_face_search/
│
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
│
├── templates/                  # HTML templates
│   ├── base.html              # Base template
│   ├── index.html             # Home page
│   ├── login.html             # Login page
│   ├── register.html          # Registration page
│   ├── dashboard.html         # User dashboard
│   ├── upload.html            # Photo upload
│   ├── matches.html           # View matches
│   ├── privacy_requests.html  # Privacy requests
│   ├── alerts.html            # Alerts page
│   ├── 404.html               # 404 error page
│   └── 500.html               # 500 error page
│
├── uploads/                    # Uploaded photos (created automatically)
└── privacy_system.db          # SQLite database (created automatically)
```

## 💾 Database Schema

The system uses SQLite with the following tables:

### Users
- `id`: Primary key
- `username`: Unique username
- `email`: Unique email address
- `password`: Hashed password
- `created_at`: Registration timestamp

### User Photos
- `id`: Primary key
- `user_id`: Foreign key to users
- `photo_path`: File path
- `photo_hash`: Perceptual hash
- `face_encoding`: Face detection data
- `uploaded_at`: Upload timestamp

### Found Matches
- `id`: Primary key
- `user_photo_id`: Foreign key to user_photos
- `source_url`: URL where photo was found
- `similarity_score`: Match confidence (0-100)
- `found_at`: Discovery timestamp
- `status`: Match status

### Privacy Requests
- `id`: Primary key
- `match_id`: Foreign key to found_matches
- `request_type`: Type of request (removal, etc.)
- `status`: Request status (pending/completed/rejected)
- `notes`: Additional information
- `created_at`: Request timestamp
- `updated_at`: Last update timestamp

### Alerts
- `id`: Primary key
- `user_id`: Foreign key to users
- `message`: Alert message
- `alert_type`: Type of alert
- `is_read`: Read status
- `created_at`: Alert timestamp

## 🎯 Usage Guide

### 1. Register an Account
1. Navigate to the home page
2. Click "Get Started Free"
3. Fill in username, email, and password
4. Click "Create Account"

### 2. Upload Photos
1. Login to your account
2. Click "Upload Photo" from the dashboard or navigation
3. Select a clear photo with your face visible
4. Click "Upload & Analyze Photo"

### 3. Search for Matches
1. Go to your dashboard
2. Click "Search" next to any uploaded photo
3. The system will simulate finding matches online
4. View results on the matches page

### 4. Request Removal
1. View matches for a photo
2. Click "Request Removal" for any match
3. Track the request status in "Privacy Requests"

### 5. Monitor Alerts
1. Click "Alerts" in the navigation
2. View all system notifications
3. Track uploads, searches, and requests

## ⚙️ Configuration

### Change Secret Key (Important for Production)
Edit `app.py` and modify:
```python
app.secret_key = 'your-new-secret-key-here'
```

### Modify Upload Settings
```python
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
```

### Database Location
By default, the database is created as `privacy_system.db` in the root directory.

## 🔒 Security Considerations

### Current Implementation
- ✅ Password hashing with SHA-256
- ✅ Secure file upload validation
- ✅ SQL injection protection (parameterized queries)
- ✅ Session management
- ✅ Input validation

### Production Recommendations
- Use environment variables for secret keys
- Implement bcrypt for password hashing
- Add rate limiting
- Use HTTPS in production
- Implement email verification
- Add two-factor authentication
- Use a production-grade database (PostgreSQL/MySQL)
- Implement proper logging
- Add CSRF token validation for forms

## 🐛 Troubleshooting

### OpenCV Installation Issues
If you encounter OpenCV installation problems:

```bash
# Try installing opencv-python-headless instead
pip uninstall opencv-python opencv-contrib-python
pip install opencv-python-headless
```

### Database Locked Error
If you get "database is locked" errors:
```bash
# Close all connections and restart the app
# Or delete privacy_system.db and restart (loses data)
```

### Port Already in Use
If port 5000 is busy:
```python
# In app.py, change the port:
app.run(debug=True, port=5001)  # Use 5001 instead
```

### No Face Detected
- Ensure the photo is well-lit
- Face should be clearly visible
- Avoid sunglasses or face coverings
- Try a different photo angle

## 📝 Features Roadmap

### Current Demo Features
- [x] User registration and authentication
- [x] Photo upload with face detection
- [x] Simulated reverse image search
- [x] Privacy request management
- [x] Alert system
- [x] Dashboard with statistics

### Future Enhancements
- [ ] Integration with real reverse image search APIs
- [ ] Email notifications
- [ ] Advanced face recognition
- [ ] Automated removal requests (GDPR compliance)
- [ ] Export privacy reports
- [ ] Multi-language support
- [ ] Mobile app
- [ ] API for third-party integration

## 🤝 Contributing

This is an educational project. Contributions, suggestions, and feedback are welcome!

## ⚠️ Disclaimer

This is a **demonstration/educational project**. The reverse image search feature is currently simulated with dummy data. For production use:

1. Integrate with actual reverse image search APIs
2. Implement real removal request workflows
3. Add proper legal compliance (GDPR, CCPA, etc.)
4. Use production-grade security measures
5. Implement proper data retention policies

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

Created for educational purposes to demonstrate ethical privacy protection technologies.

## 📞 Support

For questions or issues:
1. Check the Troubleshooting section
2. Review the code comments
3. Check Flask and OpenCV documentation

---

**Note**: This system is designed for educational purposes and to raise awareness about digital privacy. Always respect privacy laws and regulations in your jurisdiction.
