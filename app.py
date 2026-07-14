from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)
app.config['TEMPLATES_AUTO_RELOAD'] = True

ATTENDANCE_FILE = 'attendance.json'
STUDENTS_FILE = 'students.json'

if not os.path.exists(ATTENDANCE_FILE):
    with open(ATTENDANCE_FILE, 'w') as f:
        json.dump([], f)

if not os.path.exists(STUDENTS_FILE):
    with open(STUDENTS_FILE, 'w') as f:
        json.dump([], f)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register_student', methods=['POST'])
def register_student():
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        student_id = data.get('student_id', '').strip()
        course = data.get('course', '').strip()
        
        if not all([name, student_id, course]):
            return jsonify({'success': False, 'error': 'Missing fields'}), 400
        
        with open(STUDENTS_FILE, 'r') as f:
            students = json.load(f)
        
        if any(s['student_id'] == student_id for s in students):
            return jsonify({'success': False, 'error': 'Student ID already exists'}), 400
        
        student = {
            'name': name,
            'student_id': student_id,
            'course': course,
            'registered_at': datetime.now().isoformat()
        }
        students.append(student)
        
        with open(STUDENTS_FILE, 'w') as f:
            json.dump(students, f, indent=2)
        
        return jsonify({'success': True, 'message': 'Student registered successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/mark_attendance', methods=['POST'])
def mark_attendance():
    try:
        data = request.get_json()
        student_id = data.get('student_id', '').strip()
        
        if not student_id:
            return jsonify({'success': False, 'error': 'Student ID required'}), 400
        
        with open(STUDENTS_FILE, 'r') as f:
            students = json.load(f)
        
        student = next((s for s in students if s['student_id'] == student_id), None)
        
        if not student:
            return jsonify({'success': False, 'error': 'Student not found'}), 404
        
        with open(ATTENDANCE_FILE, 'r') as f:
            attendance = json.load(f)
        
        today = datetime.now().strftime('%Y-%m-%d')
        existing = next((a for a in attendance if a['student_id'] == student_id and a['date'] == today), None)
        
        if existing:
            return jsonify({'success': False, 'error': 'Already marked present today'}), 400
        
        record = {
            'name': student['name'],
            'student_id': student['student_id'],
            'course': student['course'],
            'time': datetime.now().strftime('%H:%M:%S'),
            'date': today,
            'status': 'Present'
        }
        attendance.append(record)
        
        with open(ATTENDANCE_FILE, 'w') as f:
            json.dump(attendance, f, indent=2)
        
        return jsonify({'success': True, 'message': f'{student["name"]} marked present'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/get_attendance', methods=['GET'])
def get_attendance():
    try:
        with open(ATTENDANCE_FILE, 'r') as f:
            attendance = json.load(f)
        return jsonify({'success': True, 'data': attendance})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/get_students', methods=['GET'])
def get_students():
    try:
        with open(STUDENTS_FILE, 'r') as f:
            students = json.load(f)
        return jsonify({'success': True, 'data': students})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/clear_all', methods=['POST'])
def clear_all():
    try:
        with open(ATTENDANCE_FILE, 'w') as f:
            json.dump([], f)
        with open(STUDENTS_FILE, 'w') as f:
            json.dump([], f)
        return jsonify({'success': True, 'message': 'All data cleared'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🎓 COLLEGE ATTENDANCE SYSTEM")
    print("="*60)
    print("✅ Server is running on http://localhost:5000")
    print("📌 Press CTRL+C to stop the server")
    print("="*60 + "\n")
    app.run(debug=True, host='127.0.0.1', port=5000)