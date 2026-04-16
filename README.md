# Smart Attendance System Using Face Recognition

A completely functional, clean, and simple attendance system using Python (Flask), OpenCV, local SQLite database, and vanilla web technologies.

## 🚀 Features
- **Student Registration**: Capture an image of a student via laptop webcam and store their face data.
- **Live Attendance**: Open the camera in the browser, detect faces, and automatically mark attendance in real-time.
- **Teacher Dashboard**: View the list of present students today, filter by date, and export to CSV.
- **Clean UI**: Modern, responsive dark/light mode dashboard without heavy frontend frameworks.

## 🛠 Prerequisites
You need **Python 3.8+** installed.
Because this project uses the `face_recognition` library, you will also need the C++ Build Tools installed on Windows to build `dlib`, OR you can install a pre-built wheel.

## ⚙️ Installation Guide

1. **Open PowerShell/Terminal** to this folder (`c:\Users\ghans\OneDrive\Desktop\web development\smart-attendance-system`)

2. **Create a Virtual Environment (Recommended but optional)**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   > ⚠️ **Note on dlib/face_recognition errors:** If `pip install` fails while building `dlib` on Windows, you can download a pre-built dlib wheel for your Python version and install it via `pip install dlib-...whl`. Alternatively, ensure "Desktop development with C++" is installed in the Visual Studio Installer.

4. **Initialize the Database**
   The database script `database.py` has already been run and instantiated an empty `attendance.db` in this folder.
   If you ever need to reset it, simply delete `attendance.db` and reinstall using:
   ```bash
   python database.py
   ```

## 🏃‍♀️ How to Run the Project

1. Run the Flask server:
   ```bash
   python app.py
   ```
2. Open your web browser and go to:
   **http://127.0.0.1:5000**

## 💡 How to Demo

1. On the web dashboard, click **Register Student** on the sidebar.
2. Enter a Name and Roll Number.
3. Click "Start Camera", allow browser camera permissions, and click "Capture & Register". Wait for the success pop-up.
4. Go to **Live Attendance**. Click "Start Scanner".
5. Show your face to the camera. You should get a beep and a notification saying you were marked present!
6. Go back to the **Dashboard** to see your record in the table. Try changing the date filter to see how data reacts.
7. Click **Export CSV** to download the day's attendance sheet!
