"""
Ethical Face Search & Privacy Alert System
Main Application File: app.py
Version: 3.0 - LLM & Generative AI Integration
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import sqlite3
import hashlib
import os
from datetime import datetime
from werkzeug.utils import secure_filename
import cv2
import numpy as np
from PIL import Image
import secrets
from dotenv import load_dotenv

# Load environment variables from .env before anything else
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", secrets.token_hex(32))
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# Register AI Blueprint
from routes.ai_routes import ai_bp
app.register_blueprint(ai_bp)

# Create uploads directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database initialization
def init_db():
    """Initialize the database with all required tables"""
    conn = sqlite3.connect('privacy_system.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # User photos table
    c.execute('''CREATE TABLE IF NOT EXISTS user_photos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        photo_path TEXT NOT NULL,
        photo_hash TEXT NOT NULL,
        face_encoding TEXT,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    # Found matches table
    c.execute('''CREATE TABLE IF NOT EXISTS found_matches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_photo_id INTEGER NOT NULL,
        source_url TEXT NOT NULL,
        similarity_score REAL,
        found_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'pending',
        FOREIGN KEY (user_photo_id) REFERENCES user_photos(id)
    )''')
    
    # Privacy requests table
    c.execute('''CREATE TABLE IF NOT EXISTS privacy_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        match_id INTEGER NOT NULL,
        request_type TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (match_id) REFERENCES found_matches(id)
    )''')
    
    # Alerts table
    c.execute('''CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        message TEXT NOT NULL,
        alert_type TEXT NOT NULL,
        is_read INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    conn.commit()
    conn.close()
    print("✓ Database initialized successfully")

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def get_db():
    """Get database connection with row factory"""
    conn = sqlite3.connect('privacy_system.db')
    conn.row_factory = sqlite3.Row
    return conn

def detect_faces(image_path):
    """Detect faces using OpenCV Haar Cascade"""
    try:
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        img = cv2.imread(image_path)
        
        if img is None:
            return False, []
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        return len(faces) > 0, faces
    except Exception as e:
        print(f"Face detection error: {e}")
        return False, []

def generate_image_hash(image_path):
    """Generate perceptual hash for image comparison"""
    try:
        img = Image.open(image_path)
        img = img.resize((8, 8), Image.LANCZOS)
        img = img.convert('L')
        pixels = list(img.getdata())
        avg = sum(pixels) / len(pixels)
        bits = ''.join(['1' if pixel > avg else '0' for pixel in pixels])
        return hex(int(bits, 2))
    except Exception as e:
        print(f"Hash generation error: {e}")
        return None

def create_alert(user_id, message, alert_type):
    """Create a new alert for a user"""
    try:
        conn = get_db()
        conn.execute(
            'INSERT INTO alerts (user_id, message, alert_type) VALUES (?, ?, ?)',
            (user_id, message, alert_type)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Alert creation error: {e}")

# Routes
@app.route('/')
def index():
    """Home page - redirects to dashboard if logged in"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required', 'error')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return redirect(url_for('register'))
        
        conn = get_db()
        try:
            conn.execute(
                'INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                (username, email, hash_password(password))
            )
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists', 'error')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Username and password are required', 'error')
            return redirect(url_for('login'))
        
        conn = get_db()
        user = conn.execute(
            'SELECT * FROM users WHERE username = ? AND password = ?',
            (username, hash_password(password))
        ).fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    """User dashboard with statistics and recent activity"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    
    # Get user photos
    photos = conn.execute(
        'SELECT * FROM user_photos WHERE user_id = ? ORDER BY uploaded_at DESC',
        (session['user_id'],)
    ).fetchall()
    
    # Get recent alerts (last 5)
    alerts = conn.execute(
        'SELECT * FROM alerts WHERE user_id = ? ORDER BY created_at DESC LIMIT 5',
        (session['user_id'],)
    ).fetchall()
    
    # Get statistics
    total_photos = len(photos)
    
    total_matches = conn.execute(
        '''SELECT COUNT(*) as count FROM found_matches fm
           JOIN user_photos up ON fm.user_photo_id = up.id
           WHERE up.user_id = ?''',
        (session['user_id'],)
    ).fetchone()['count']
    
    pending_requests = conn.execute(
        '''SELECT COUNT(*) as count FROM privacy_requests pr
           JOIN found_matches fm ON pr.match_id = fm.id
           JOIN user_photos up ON fm.user_photo_id = up.id
           WHERE up.user_id = ? AND pr.status = 'pending' ''',
        (session['user_id'],)
    ).fetchone()['count']
    
    conn.close()
    
    return render_template('dashboard.html', 
                         photos=photos,
                         alerts=alerts,
                         total_photos=total_photos,
                         total_matches=total_matches,
                         pending_requests=pending_requests)

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    """Photo upload with face detection"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Check if file was uploaded
        if 'photo' not in request.files:
            flash('No file uploaded', 'error')
            return redirect(request.url)
        
        file = request.files['photo']
        
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            # Secure filename
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{session['user_id']}_{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            
            # Save file
            file.save(filepath)
            
            # Detect faces
            has_face, faces = detect_faces(filepath)
            
            if not has_face:
                os.remove(filepath)
                flash('No face detected in the image. Please upload a clear photo with a visible face.', 'error')
                return redirect(request.url)
            
            # Generate hash
            photo_hash = generate_image_hash(filepath)
            
            if photo_hash is None:
                os.remove(filepath)
                flash('Error processing image. Please try another photo.', 'error')
                return redirect(request.url)
            
            # Save to database
            conn = get_db()
            try:
                conn.execute(
                    'INSERT INTO user_photos (user_id, photo_path, photo_hash) VALUES (?, ?, ?)',
                    (session['user_id'], filepath, photo_hash)
                )
                conn.commit()
                
                # Create alert
                create_alert(session['user_id'], f'New photo uploaded successfully with {len(faces)} face(s) detected', 'upload')
                
                flash(f'Photo uploaded successfully! {len(faces)} face(s) detected.', 'success')
                return redirect(url_for('dashboard'))
            except Exception as e:
                os.remove(filepath)
                flash('Error saving photo. Please try again.', 'error')
                print(f"Database error: {e}")
            finally:
                conn.close()
        else:
            flash('Invalid file type. Please upload an image file (PNG, JPG, JPEG, GIF)', 'error')
    
    return render_template('upload.html')

@app.route('/search/<int:photo_id>')
def search(photo_id):
    """Search for photo matches across the internet (simulated)"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    photo = conn.execute(
        'SELECT * FROM user_photos WHERE id = ? AND user_id = ?',
        (photo_id, session['user_id'])
    ).fetchone()
    
    if not photo:
        flash('Photo not found', 'error')
        conn.close()
        return redirect(url_for('dashboard'))
    
    # Simulate search results (in production, this would call real reverse image search APIs)
    demo_results = [
        {'url': 'https://socialmedia.example.com/profile/user123', 'similarity': 95},
        {'url': 'https://blog.example.com/author/profile', 'similarity': 88},
        {'url': 'https://gallery.example.com/photos/2023/image456', 'similarity': 82},
        {'url': 'https://news.example.com/article/staff-photo', 'similarity': 78},
        {'url': 'https://forum.example.com/users/avatar789', 'similarity': 72},
    ]
    
    # Check if already searched
    existing_matches = conn.execute(
        'SELECT COUNT(*) as count FROM found_matches WHERE user_photo_id = ?',
        (photo_id,)
    ).fetchone()['count']
    
    if existing_matches == 0:
        # Save demo results to database
        for result in demo_results:
            conn.execute(
                'INSERT INTO found_matches (user_photo_id, source_url, similarity_score) VALUES (?, ?, ?)',
                (photo_id, result['url'], result['similarity'])
            )
        
        create_alert(session['user_id'], f'Search completed: {len(demo_results)} potential matches found', 'search')
        conn.commit()
        flash(f'Search completed! Found {len(demo_results)} potential matches.', 'success')
    else:
        flash('Search results already available for this photo.', 'success')
    
    conn.close()
    
    return redirect(url_for('matches', photo_id=photo_id))

@app.route('/matches/<int:photo_id>')
def matches(photo_id):
    """View all matches for a specific photo"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    
    photo = conn.execute(
        'SELECT * FROM user_photos WHERE id = ? AND user_id = ?',
        (photo_id, session['user_id'])
    ).fetchone()
    
    if not photo:
        flash('Photo not found', 'error')
        conn.close()
        return redirect(url_for('dashboard'))
    
    matches = conn.execute(
        'SELECT * FROM found_matches WHERE user_photo_id = ? ORDER BY similarity_score DESC',
        (photo_id,)
    ).fetchall()
    
    conn.close()
    
    return render_template('matches_ai.html', photo=photo, matches=matches)

@app.route('/request_removal/<int:match_id>')
def request_removal(match_id):
    """Request removal of a photo from a specific source"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    
    # Verify match belongs to user
    match = conn.execute(
        '''SELECT fm.*, up.user_id FROM found_matches fm
           JOIN user_photos up ON fm.user_photo_id = up.id
           WHERE fm.id = ? AND up.user_id = ?''',
        (match_id, session['user_id'])
    ).fetchone()
    
    if not match:
        flash('Match not found', 'error')
        conn.close()
        return redirect(url_for('dashboard'))
    
    # Check if request already exists
    existing_request = conn.execute(
        'SELECT id FROM privacy_requests WHERE match_id = ?',
        (match_id,)
    ).fetchone()
    
    if existing_request:
        flash('Removal request already submitted for this match', 'error')
    else:
        # Create removal request
        conn.execute(
            'INSERT INTO privacy_requests (match_id, request_type, notes) VALUES (?, ?, ?)',
            (match_id, 'removal', 'User requested image removal from this source')
        )
        
        create_alert(session['user_id'], 'Privacy removal request submitted successfully', 'request')
        conn.commit()
        
        flash('Removal request submitted successfully!', 'success')
    
    conn.close()
    
    return redirect(url_for('privacy_requests'))

@app.route('/privacy_requests')
def privacy_requests():
    """View all privacy requests"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    
    requests = conn.execute(
        '''SELECT pr.*, fm.source_url, fm.similarity_score
           FROM privacy_requests pr
           JOIN found_matches fm ON pr.match_id = fm.id
           JOIN user_photos up ON fm.user_photo_id = up.id
           WHERE up.user_id = ?
           ORDER BY pr.created_at DESC''',
        (session['user_id'],)
    ).fetchall()
    
    conn.close()
    
    return render_template('privacy_requests.html', requests=requests)

@app.route('/alerts')
def alerts():
    """View all user alerts"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    
    all_alerts = conn.execute(
        'SELECT * FROM alerts WHERE user_id = ? ORDER BY created_at DESC',
        (session['user_id'],)
    ).fetchall()
    
    # Mark all alerts as read
    conn.execute('UPDATE alerts SET is_read = 1 WHERE user_id = ?', (session['user_id'],))
    conn.commit()
    conn.close()
    
    return render_template('alerts.html', alerts=all_alerts)


@app.route("/ai_assistant")
def ai_assistant():
    """AI Privacy Assistant page"""
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("ai_assistant.html")

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    return render_template('500.html'), 500

if __name__ == '__main__':
    init_db()
    print("=" * 60)
    print(" " * 10 + "Ethical Face Search & Privacy Alert System")
    print("=" * 60)
    print("✓ Database initialized successfully")
    print("✓ Server starting on http://127.0.0.1:5000")
    print("=" * 60)
    print("\n📌 Features:")
    print("   • Face Detection & Upload")
    print("   • Reverse Image Search Simulation")
    print("   • Privacy Request Management")
    print("   • Real-time Alerts System")
    print("\n⚠️  Note: This is a demonstration system")
    print("=" * 60)
    app.run(debug=True, port=5000, host='0.0.0.0')
