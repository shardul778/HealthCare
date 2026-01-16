# 🏥 MediCheck - AI Symptom Checker

A comprehensive medical symptom checker application with interactive symptom wheel, TF-IDF + Random Forest analysis, user authentication, and doctor profiles.

## ✨ Features

### 🎯 Interactive Symptom Selection
- **Symptom Wheel**: Visual circular interface with categorized symptoms
- **Categories**: General, Respiratory, Digestive, Neurological, Skin, Cardiovascular
- **Multi-select**: Choose multiple symptoms from different categories
- **Visual Feedback**: Active categories and selected symptoms highlighted

### 🤖 AI-Powered Analysis
- **TF-IDF Vectorization**: Text feature extraction from symptoms
- **Random Forest Classifier**: Machine learning for condition prediction
- **Confidence Scores**: Probability-based predictions with confidence levels
- **15+ Medical Conditions**: Common illnesses with symptom mappings

### 👥 User Management
- **Patient Registration**: Sign up for symptom checking
- **Doctor Registration**: Professional healthcare provider accounts
- **Secure Authentication**: Password hashing with bcrypt
- **Session Management**: User-specific consultation history

### 🏥 Doctor Profiles
- **Professional Information**: Qualification, experience, specialization
- **Hospital Details**: Current workplace and consultation fees
- **Rating System**: Patient feedback and ratings
- **Booking Integration**: Direct consultation booking

### 📊 Consultation Tracking
- **History**: All symptom analyses and predictions
- **Confidence Metrics**: Track prediction accuracy over time
- **Doctor Assignments**: Link consultations with healthcare providers

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- pip package manager

### Installation

1. **Install Dependencies:**
```bash
pip install flask flask-cors scikit-learn pandas numpy bcrypt
```
Note: `sqlite3` is part of Python's standard library and doesn't need to be installed separately.

2. **Run the Application:**
```bash
python medical_app.py
```

3. **Setup Sample Data:**
```bash
python setup_medical_app.py
```

4. **Access the Application:**
- Open your browser and go to `http://localhost:5002`
- The web interface will load automatically

## 📁 File Structure

```
├── medical_app.py              # Main Flask application
├── setup_medical_app.py         # Sample data setup
├── templates/
│   └── index.html              # Frontend interface
├── medical_app.db              # SQLite database (auto-generated)
└── README_Medical_App.md       # This file
```

## 🔧 API Endpoints

### Authentication
```http
POST /api/register
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@email.com",
  "password": "password123",
  "user_type": "patient"  // or "doctor"
}
```

```http
POST /api/login
Content-Type: application/json

{
  "username": "john_doe",
  "password": "password123"
}
```

### Symptoms & Analysis
```http
GET /api/symptoms
```
Returns categorized symptoms with descriptions.

```http
POST /api/predict
Content-Type: application/json

{
  "symptoms": ["Fever", "Cough", "Headache"],
  "user_id": 1
}
```

### Doctors & Consultations
```http
GET /api/doctors
```
Returns list of all doctors with profiles.

```http
GET /api/consultations/{user_id}
```
Returns consultation history for a user.

## 🎯 How to Use

### For Patients:
1. **Register/Login**: Create account or login
2. **Select Symptoms**: Click categories on the wheel, then choose specific symptoms
3. **Get Analysis**: AI analyzes symptoms and predicts possible conditions
4. **View Doctors**: See recommended doctors based on predicted condition
5. **Book Consultation**: Connect with healthcare professionals

### For Doctors:
1. **Register as Doctor**: Create professional profile
2. **View Consultations**: Access patient symptom analyses
3. **Provide Advice**: Give medical recommendations
4. **Manage Profile**: Update qualifications and availability

## 🧠 ML Model Details

### Data Processing
- **Symptom Text**: Combined into feature vectors
- **TF-IDF**: Term Frequency-Inverse Document Frequency
- **Feature Matrix**: 100-dimensional symptom vectors

### Model Architecture
- **Algorithm**: Random Forest Classifier
- **Estimators**: 100 decision trees
- **Training Data**: Symptom-condition mappings
- **Features**: Symptom combinations and frequencies

### Medical Conditions Covered
- Common Cold, Flu, COVID-19
- Migraine, Food Poisoning, Gastroenteritis
- Allergy, Sinusitis, Bronchitis, Pneumonia
- Hypertension, Diabetes, Anemia
- Anxiety, Depression

## 🏥 Sample Doctors Available

| Doctor | Specialization | Experience | Fee | Rating |
|--------|----------------|------------|-----|--------|
| Dr. Rahul Sharma | General Physician | 15 years | ₹500 | 4.8 |
| Dr. Priya Patel | Cardiologist | 12 years | ₹800 | 4.9 |
| Dr. Arjun Verma | Neurologist | 10 years | ₹1000 | 4.7 |
| Dr. Anjali Gupta | Dermatologist | 8 years | ₹600 | 4.6 |
| Dr. Rajesh Kumar | Pediatrician | 14 years | ₹400 | 4.8 |

## 🎨 UI Features

### Symptom Wheel
- **Interactive Categories**: Click to expand symptom lists
- **Visual Feedback**: Hover effects and active states
- **Smooth Animations**: CSS transitions and transforms
- **Responsive Design**: Works on all screen sizes

### Results Display
- **Confidence Visualization**: Progress bars with color coding
- **Medical Disclaimer**: Important safety information
- **Symptom Summary**: Clear display of selected symptoms
- **Doctor Recommendations**: Professional healthcare options

## 🔒 Security Features

- **Password Hashing**: bcrypt for secure password storage
- **Input Validation**: Server-side validation for all inputs
- **SQL Injection Protection**: Parameterized queries
- **Session Management**: Secure user sessions

## 📊 Database Schema

### Tables:
- **users**: Authentication and user management
- **doctors**: Professional healthcare profiles
- **symptoms**: Medical symptom catalog
- **conditions**: Medical conditions and diseases
- **symptom_condition_mapping**: Symptom-disease relationships
- **consultations**: Patient analysis history

## 🚨 Medical Disclaimer

**Important**: This application is for informational purposes only and is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of qualified healthcare providers with any questions you may have regarding a medical condition.

## 🛠️ Technologies Used

### Backend:
- **Flask**: Web framework
- **SQLite**: Database
- **scikit-learn**: Machine learning
- **pandas**: Data manipulation
- **bcrypt**: Password hashing

### Frontend:
- **HTML5/CSS3**: Structure and styling
- **Tailwind CSS**: Utility-first CSS framework
- **JavaScript**: Interactivity
- **Lucide Icons**: Icon library

## 🔄 Future Enhancements

- [ ] Mobile app development
- [ ] Real-time chat with doctors
- [ ] Integration with medical labs
- [ ] Prescription management
- [ ] Payment processing
- [ ] Video consultations
- [ ] ML model improvement with more data

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Made with ❤️ for Better Healthcare Access**
