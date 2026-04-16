import os
import base64
from flask import Flask, render_template, request, jsonify, Response
from datetime import datetime
import csv
import io
from database import get_db_connection, init_db

# Attempt to load AI tools
try:
    import cv2
    import numpy as np
    import face_recognition
    HAS_AI = True
    print("AI modules successfully loaded!")
except ImportError as e:
    HAS_AI = False
    print(f"Warning: Running in MOCK Mode due to missing dependency: {e}")

app = Flask(__name__)

if not os.path.exists('attendance.db'):
    init_db()

def get_all_known_faces():
    conn = get_db_connection()
    students = conn.execute("SELECT id, name, roll_no, encoding FROM students").fetchall()
    conn.close()
    
    known_encodings = []
    known_student_ids = []
    known_names = []
    
    for row in students:
        if HAS_AI:
            encoding = np.frombuffer(row['encoding'], dtype=np.float64)
            known_encodings.append(encoding)
        else:
            known_encodings.append(row['encoding'])
            
        known_student_ids.append(row['id'])
        known_names.append(row['name'])
        
    return known_encodings, known_student_ids, known_names

def decode_base64_image(base64_str):
    if ',' in base64_str:
        base64_str = base64_str.split(',')[1]
    
    if HAS_AI:
        nparr = np.frombuffer(base64.b64decode(base64_str), np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return base64_str  # For mock mode

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/attendance')
def attendance_page():
    return render_template('attendance.html')

@app.route('/api/dashboard_data', methods=['GET'])
def get_dashboard_data():
    date_filter = request.args.get('date', datetime.now().strftime("%Y-%m-%d"))
    
    conn = get_db_connection()
    query = """
        SELECT a.id, s.name, s.roll_no, a.date, a.time
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        WHERE a.date = ?
        ORDER BY a.time DESC
    """
    records = conn.execute(query, (date_filter,)).fetchall()
    conn.close()
    
    data = [dict(row) for row in records]
    return jsonify({"success": True, "data": data, "date": date_filter})

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    roll_no = data.get('roll_no')
    image_data = data.get('image')
    
    if not name or not roll_no or not image_data:
        return jsonify({"success": False, "message": "Missing required fields"}), 400
        
    try:
        if HAS_AI:
            rgb_img = decode_base64_image(image_data)
            encodings = face_recognition.face_encodings(rgb_img)
            
            if len(encodings) == 0:
                return jsonify({"success": False, "message": "No face detected in the image."}), 400
            elif len(encodings) > 1:
                return jsonify({"success": False, "message": "Multiple faces detected."}), 400
                
            face_encoding_bytes = encodings[0].tobytes()
        else:
            # Mock mode encoding
            face_encoding_bytes = b"mock_encoding_data"
            
        conn = get_db_connection()
        try:
            conn.execute("INSERT INTO students (roll_no, name, encoding) VALUES (?, ?, ?)",
                         (roll_no, name, face_encoding_bytes))
            conn.commit()
        except Exception as e:
            conn.rollback()
            return jsonify({"success": False, "message": f"Database error: {str(e)}"}), 400
        finally:
            conn.close()
            
        return jsonify({"success": True, "message": f"Successfully registered {name} ({roll_no})"}), 201
        
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/recognize', methods=['POST'])
def recognize():
    data = request.json
    image_data = data.get('image')
    
    if not image_data:
        return jsonify({"success": False, "message": "No image provided"}), 400
        
    try:
        known_encodings, known_ids, known_names = get_all_known_faces()
        if len(known_encodings) == 0:
            return jsonify({"success": False, "message": "No students registered yet."})
             
        if HAS_AI:
            rgb_img = decode_base64_image(image_data)
            face_locations = face_recognition.face_locations(rgb_img)
            face_encodings = face_recognition.face_encodings(rgb_img, face_locations)
            
            if len(face_encodings) == 0:
                return jsonify({"success": True, "recognized": False, "message": "No face found."})
                
            face_encoding = face_encodings[0]
            matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
            face_distances = face_recognition.face_distance(known_encodings, face_encoding)
            
            best_match_index = np.argmin(face_distances)
            is_match = matches[best_match_index]
        else:
            # Mock mode logic: randomly recognize any known student
            import random
            is_match = random.random() > 0.3 # 70% chance to mock recognize
            if len(known_encodings) > 0:
                best_match_index = random.randint(0, len(known_ids) - 1)
            else:
                is_match = False
            
        if is_match:
            student_id = known_ids[best_match_index]
            student_name = known_names[best_match_index]
            
            now = datetime.now()
            current_date = now.strftime("%Y-%m-%d")
            current_time = now.strftime("%H:%M:%S")
            
            conn = get_db_connection()
            try:
                conn.execute(
                    "INSERT INTO attendance (student_id, date, time) VALUES (?, ?, ?)",
                    (student_id, current_date, current_time)
                )
                conn.commit()
                message = f"Attendance marked for {student_name}" + (" (Mock Mode)" if not HAS_AI else "")
                is_new = True
            except Exception as e:
                message = f"{student_name} already marked present today"
                is_new = False
            finally:
                conn.close()
                
            return jsonify({
                "success": True, 
                "recognized": True, 
                "name": student_name,
                "is_new": is_new,
                "message": message
            })
            
        return jsonify({"success": True, "recognized": False, "message": "Face not recognized."})
        
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/export_csv', methods=['GET'])
def export_csv():
    date_filter = request.args.get('date', datetime.now().strftime("%Y-%m-%d"))
    
    conn = get_db_connection()
    query = """
        SELECT s.roll_no, s.name, a.date, a.time
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        WHERE a.date = ?
        ORDER BY a.time DESC
    """
    records = conn.execute(query, (date_filter,)).fetchall()
    conn.close()
    
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Roll Number', 'Name', 'Date', 'Time'])
    for record in records:
        cw.writerow([record['roll_no'], record['name'], record['date'], record['time']])
        
    output = si.getvalue()
    
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename=attendance_{date_filter}.csv"}
    )

@app.route('/api/students', methods=['GET'])
def get_students():
    conn = get_db_connection()
    students = conn.execute("SELECT id, name, roll_no FROM students ORDER BY name").fetchall()
    conn.close()
    return jsonify({"success": True, "data": [dict(s) for s in students]})

@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    conn = get_db_connection()
    try:
        # Delete attendance records first (foreign key constraint)
        conn.execute("DELETE FROM attendance WHERE student_id = ?", (student_id,))
        # Delete student
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        return jsonify({"success": True, "message": "Student deleted successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        conn.close()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
