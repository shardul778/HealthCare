import sqlite3
import bcrypt

def setup_sample_data():
    """Setup sample doctors and test users"""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    # Sample doctors
    doctors_data = [
        {
            'username': 'dr_rahul_sharma',
            'email': 'rahul.sharma@medicheck.com',
            'password': 'doctor123',
            'name': 'Dr. Rahul Sharma',
            'specialization': 'General Physician',
            'experience_years': 15,
            'qualification': 'MBBS, MD',
            'hospital': 'City General Hospital',
            'consultation_fee': 500,
            'rating': 4.8
        },
        {
            'username': 'dr_priya_patel',
            'email': 'priya.patel@medicheck.com',
            'password': 'doctor123',
            'name': 'Dr. Priya Patel',
            'specialization': 'Cardiologist',
            'experience_years': 12,
            'qualification': 'MBBS, MD (Cardiology)',
            'hospital': 'Heart Care Center',
            'consultation_fee': 800,
            'rating': 4.9
        },
        {
            'username': 'dr_arjun_verma',
            'email': 'arjun.verma@medicheck.com',
            'password': 'doctor123',
            'name': 'Dr. Arjun Verma',
            'specialization': 'Neurologist',
            'experience_years': 10,
            'qualification': 'MBBS, MD (Neurology)',
            'hospital': 'Neuro Care Hospital',
            'consultation_fee': 1000,
            'rating': 4.7
        },
        {
            'username': 'dr_anjali_gupta',
            'email': 'anjali.gupta@medicheck.com',
            'password': 'doctor123',
            'name': 'Dr. Anjali Gupta',
            'specialization': 'Dermatologist',
            'experience_years': 8,
            'qualification': 'MBBS, MD (Dermatology)',
            'hospital': 'Skin Care Clinic',
            'consultation_fee': 600,
            'rating': 4.6
        },
        {
            'username': 'dr_rajesh_kumar',
            'email': 'rajesh.kumar@medicheck.com',
            'password': 'doctor123',
            'name': 'Dr. Rajesh Kumar',
            'specialization': 'Pediatrician',
            'experience_years': 14,
            'qualification': 'MBBS, MD (Pediatrics)',
            'hospital': 'Children\'s Hospital',
            'consultation_fee': 400,
            'rating': 4.8
        }
    ]
    
    # Insert doctors
    for doctor_data in doctors_data:
        # Check if user already exists
        cursor.execute('SELECT id FROM users WHERE username = ?', (doctor_data['username'],))
        if cursor.fetchone():
            continue
        
        # Insert user
        hashed_password = bcrypt.hashpw(doctor_data['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute('''
            INSERT INTO users (username, email, password, user_type)
            VALUES (?, ?, ?, 'doctor')
        ''', (doctor_data['username'], doctor_data['email'], hashed_password))
        
        user_id = cursor.lastrowid
        
        # Insert doctor profile
        cursor.execute('''
            INSERT INTO doctors (user_id, name, specialization, experience_years, 
                               qualification, hospital, consultation_fee, rating)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, doctor_data['name'], doctor_data['specialization'], 
              doctor_data['experience_years'], doctor_data['qualification'],
              doctor_data['hospital'], doctor_data['consultation_fee'], doctor_data['rating']))
    
    # Sample test patients
    patients_data = [
        {
            'username': 'john_doe',
            'email': 'john.doe@email.com',
            'password': 'patient123'
        },
        {
            'username': 'jane_smith',
            'email': 'jane.smith@email.com',
            'password': 'patient123'
        }
    ]
    
    # Insert patients
    for patient_data in patients_data:
        cursor.execute('SELECT id FROM users WHERE username = ?', (patient_data['username'],))
        if cursor.fetchone():
            continue
        
        hashed_password = bcrypt.hashpw(patient_data['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute('''
            INSERT INTO users (username, email, password, user_type)
            VALUES (?, ?, ?, 'patient')
        ''', (patient_data['username'], patient_data['email'], hashed_password))
    
    conn.commit()
    conn.close()
    print("Sample data setup completed!")

if __name__ == "__main__":
    setup_sample_data()
