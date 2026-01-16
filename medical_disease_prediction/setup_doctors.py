import sqlite3
import bcrypt

def setup_doctors():
    """Create doctors with their credentials"""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    # Create users table for doctors
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            user_type TEXT DEFAULT 'patient',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create doctors table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT NOT NULL,
            specialization TEXT NOT NULL,
            experience_years INTEGER,
            qualification TEXT,
            hospital TEXT,
            consultation_fee REAL,
            rating REAL DEFAULT 0.0,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Doctor credentials and information
    doctors_data = [
        {
            'username': 'dr_smith',
            'email': 'smith@hospital.com',
            'password': 'doctor123',
            'name': 'Dr. Sarah Smith',
            'specialization': 'General Medicine',
            'experience_years': 15,
            'qualification': 'MD, MBBS',
            'hospital': 'City General Hospital',
            'consultation_fee': 150.0,
            'rating': 4.8
        },
        {
            'username': 'dr_johnson',
            'email': 'johnson@clinic.com',
            'password': 'doctor123',
            'name': 'Dr. Michael Johnson',
            'specialization': 'Internal Medicine',
            'experience_years': 12,
            'qualification': 'MD, FACP',
            'hospital': 'Medical Center Clinic',
            'consultation_fee': 200.0,
            'rating': 4.9
        },
        {
            'username': 'dr_williams',
            'email': 'williams@health.com',
            'password': 'doctor123',
            'name': 'Dr. Emily Williams',
            'specialization': 'Family Medicine',
            'experience_years': 10,
            'qualification': 'MD, FAAFP',
            'hospital': 'Family Health Center',
            'consultation_fee': 120.0,
            'rating': 4.7
        },
        {
            'username': 'dr_brown',
            'email': 'brown@specialty.com',
            'password': 'doctor123',
            'name': 'Dr. Robert Brown',
            'specialization': 'Emergency Medicine',
            'experience_years': 18,
            'qualification': 'MD, FACEP',
            'hospital': 'Emergency Care Hospital',
            'consultation_fee': 250.0,
            'rating': 4.6
        },
        {
            'username': 'dr_davis',
            'email': 'davis@pediatrics.com',
            'password': 'doctor123',
            'name': 'Dr. Lisa Davis',
            'specialization': 'Pediatrics',
            'experience_years': 8,
            'qualification': 'MD, FAAP',
            'hospital': 'Children\'s Medical Center',
            'consultation_fee': 180.0,
            'rating': 4.9
        }
    ]
    
    # Insert doctors
    for doctor_data in doctors_data:
        # Hash password
        hashed_password = bcrypt.hashpw(doctor_data['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Insert user
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, email, password, user_type)
            VALUES (?, ?, ?, 'doctor')
        ''', (doctor_data['username'], doctor_data['email'], hashed_password))
        
        # Get user ID
        cursor.execute('SELECT id FROM users WHERE username = ?', (doctor_data['username'],))
        user_id = cursor.fetchone()[0]
        
        # Insert doctor
        cursor.execute('''
            INSERT OR IGNORE INTO doctors (user_id, name, specialization, experience_years, 
                                       qualification, hospital, consultation_fee, rating)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, doctor_data['name'], doctor_data['specialization'], 
               doctor_data['experience_years'], doctor_data['qualification'],
               doctor_data['hospital'], doctor_data['consultation_fee'], doctor_data['rating']))
    
    conn.commit()
    conn.close()
    print("Doctors setup completed!")
    print("Available doctors:")
    for doctor in doctors_data:
        print(f"- {doctor['name']} ({doctor['specialization']}) - Username: {doctor['username']}")

if __name__ == '__main__':
    setup_doctors()
