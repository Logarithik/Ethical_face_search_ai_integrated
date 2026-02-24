# Quick Start Guide

## Ethical Face Search & Privacy Alert System

### 🚀 Option 1: Automated Setup (Recommended)

1. **Run the setup script:**

   **Windows:**
   ```bash
   python setup.py
   ```

   **macOS/Linux:**
   ```bash
   python3 setup.py
   ```

2. **Activate virtual environment:**

   **Windows:**
   ```bash
   venv\Scripts\activate
   ```

   **macOS/Linux:**
   ```bash
   source venv/bin/activate
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Open browser:**
   ```
   http://127.0.0.1:5000
   ```

---

### 🛠️ Option 2: Manual Setup

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

2. **Activate virtual environment:**

   **Windows:**
   ```bash
   venv\Scripts\activate
   ```

   **macOS/Linux:**
   ```bash
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Access the application:**
   ```
   http://127.0.0.1:5000
   ```

---

### 📝 First-Time Usage

1. **Register an account**
   - Click "Get Started Free"
   - Fill in your details
   - Create your account

2. **Upload a photo**
   - Login to your account
   - Click "Upload Photo"
   - Select a clear photo with your face
   - Upload and analyze

3. **Search for matches**
   - Go to Dashboard
   - Click "Search" on your photo
   - View the found matches

4. **Request removal**
   - View matches
   - Click "Request Removal" for any match
   - Track status in "Privacy Requests"

---

### ⚠️ Troubleshooting

**Port 5000 already in use?**
- Change the port in `app.py`:
  ```python
  app.run(debug=True, port=5001)
  ```

**OpenCV installation issues?**
- Try: `pip install opencv-python-headless`

**No face detected?**
- Use a well-lit, clear photo
- Make sure your face is visible
- Avoid sunglasses or masks

**Database errors?**
- Delete `privacy_system.db` and restart
- The database will be recreated automatically

---

### 📚 Documentation

For detailed information, see:
- **README.md** - Complete documentation
- **app.py** - Code comments and implementation details

---

### 🎯 Key Features

✅ Face detection using OpenCV  
✅ Secure user authentication  
✅ Photo upload and management  
✅ Reverse image search (simulated)  
✅ Privacy request tracking  
✅ Real-time alerts  
✅ Dashboard with statistics  

---

### 💡 Tips

- Upload clear, well-lit photos for best results
- Check alerts regularly for updates
- Track your privacy requests in the dashboard
- The system is currently in demo mode with simulated searches

---

**Need help?** Check the README.md or review the troubleshooting section.

---

**🔒 Privacy Note:** Your photos are stored locally and only used for face detection. This is a demonstration system for educational purposes.
