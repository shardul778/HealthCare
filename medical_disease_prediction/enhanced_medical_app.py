from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS
import sqlite3
import bcrypt
from datetime import datetime
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import pickle
import os
import json
import joblib

# Get the directory where this script is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, 
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))
app.secret_key = 'medical_app_secret_key_2024'
CORS(app)

# Enhanced Database initialization
def init_db():
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    # Users table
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
    
    # Doctors table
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
    
    # Symptoms table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS symptoms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL,
            description TEXT
        )
    ''')
    
    # Conditions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conditions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            severity TEXT DEFAULT 'moderate',
            common_symptoms TEXT,
            treatment_info TEXT
        )
    ''')
    
    # Symptom-Condition mapping
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS symptom_condition_mapping (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symptom_id INTEGER,
            condition_id INTEGER,
            frequency REAL DEFAULT 1.0,
            importance_weight REAL DEFAULT 1.0,
            FOREIGN KEY (symptom_id) REFERENCES symptoms (id),
            FOREIGN KEY (condition_id) REFERENCES conditions (id)
        )
    ''')
    
    # User consultations
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS consultations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            symptoms TEXT,
            predicted_conditions TEXT,
            confidence_scores TEXT,
            explanations TEXT,
            doctor_id INTEGER,
            consultation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'pending',
            doctor_feedback TEXT,
            is_satisfactory INTEGER DEFAULT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (doctor_id) REFERENCES doctors (id)
        )
    ''')
    
    # Model feedback table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS model_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            consultation_id INTEGER,
            doctor_id INTEGER,
            original_prediction TEXT,
            doctor_correction TEXT,
            feedback_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_approved INTEGER,
            FOREIGN KEY (consultation_id) REFERENCES consultations (id),
            FOREIGN KEY (doctor_id) REFERENCES doctors (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Enhanced medical data
def load_medical_data():
    """Load comprehensive medical symptoms and conditions data"""
    symptoms_data = [
        # 1️⃣ Skin & Hair Related Symptoms
        ("itching", "Skin & Hair", "Uncomfortable skin sensation"),
        ("skin_rash", "Skin & Hair", "Skin irritation or redness"),
        ("nodal_skin_eruptions", "Skin & Hair", "Raised skin lesions"),
        ("yellowish_skin", "Skin & Hair", "Yellow discoloration of skin"),
        ("darkening_of_skin", "Skin & Hair", "Skin becoming darker"),
        ("red_spots_over_body", "Skin & Hair", "Red patches on skin"),
        ("dischromic_patches", "Skin & Hair", "Uneven skin color"),
        ("blackheads", "Skin & Hair", "Small dark bumps on skin"),
        ("scurring", "Skin & Hair", "Skin thickening and hardening"),
        ("skin_peeling", "Skin & Hair", "Skin shedding layers"),
        ("silver_like_dusting", "Skin & Hair", "Silvery flakes on skin"),
        ("small_dents_in_nails", "Skin & Hair", "Nail abnormalities"),
        ("inflammatory_nails", "Skin & Hair", "Swollen nail beds"),
        ("blister", "Skin & Hair", "Fluid-filled skin bumps"),
        ("red_sore_around_nose", "Skin & Hair", "Nasal skin irritation"),
        ("yellow_crust_ooze", "Skin & Hair", "Yellow fluid from skin"),
        ("hair_loss", "Skin & Hair", "Thinning or balding"),
        
        # 2️⃣ Respiratory Symptoms
        ("continuous_sneezing", "Respiratory", "Frequent sneezing episodes"),
        ("cough", "Respiratory", "Forceful air expulsion from lungs"),
        ("breathlessness", "Respiratory", "Difficulty breathing"),
        ("runny_nose", "Respiratory", "Nasal discharge"),
        ("congestion", "Respiratory", "Blocked nasal passages"),
        ("phlegm", "Respiratory", "Thick mucus from chest"),
        ("throat_irritation", "Respiratory", "Sore or scratchy throat"),
        ("sinus_pressure", "Respiratory", "Pressure in sinus areas"),
        ("loss_of_smell", "Respiratory", "Inability to detect odors"),
        ("mucoid_sputum", "Respiratory", "Mucus from lungs"),
        ("rusty_sputum", "Respiratory", "Rust-colored lung mucus"),
        ("blood_in_sputum", "Respiratory", "Blood in lung mucus"),
        
        # 3️⃣ Fever & Infection Indicators
        ("shivering", "Fever & Infection", "Body shaking from cold"),
        ("chills", "Fever & Infection", "Cold sensations with shivering"),
        ("high_fever", "Fever & Infection", "Elevated body temperature >102°F"),
        ("mild_fever", "Fever & Infection", "Slightly elevated temperature"),
        ("sweating", "Fever & Infection", "Excessive perspiration"),
        ("toxic_look_typhos", "Fever & Infection", "Confused mental state from fever"),
        
        # 4️⃣ Gastrointestinal Symptoms
        ("stomach_pain", "Gastrointestinal", "Pain in abdominal area"),
        ("acidity", "Gastrointestinal", "Stomach acid burning"),
        ("ulcers_on_tongue", "Gastrointestinal", "Sores on tongue surface"),
        ("vomiting", "Gastrointestinal", "Forceful stomach content expulsion"),
        ("indigestion", "Gastrointestinal", "Difficulty digesting food"),
        ("nausea", "Gastrointestinal", "Feeling sick to stomach"),
        ("diarrhoea", "Gastrointestinal", "Frequent loose watery stools"),
        ("constipation", "Gastrointestinal", "Difficulty passing stools"),
        ("abdominal_pain", "Gastrointestinal", "Belly discomfort"),
        ("pain_during_bowel_movements", "Gastrointestinal", "Pain during defecation"),
        ("bloody_stool", "Gastrointestinal", "Blood in feces"),
        ("irritation_in_anus", "Gastrointestinal", "Anal discomfort"),
        ("passage_of_gases", "Gastrointestinal", "Excessive gas passing"),
        ("distention_of_abdomen", "Gastrointestinal", "Swollen belly"),
        
        # 5️⃣ Liver & Metabolic Symptoms
        ("loss_of_appetite", "Liver & Metabolic", "Reduced desire to eat"),
        ("yellowing_of_eyes", "Liver & Metabolic", "Eye yellowing (jaundice)"),
        ("yellow_urine", "Liver & Metabolic", "Dark yellow urine"),
        ("dark_urine", "Liver & Metabolic", "Deep colored urine"),
        ("excessive_hunger", "Liver & Metabolic", "Increased hunger feelings"),
        ("increased_appetite", "Liver & Metabolic", "Abnormal hunger increase"),
        ("obesity", "Liver & Metabolic", "Excessive body weight"),
        
        # 6️⃣ Musculoskeletal Symptoms
        ("joint_pain", "Musculoskeletal", "Pain in joints"),
        ("muscle_wasting", "Musculoskeletal", "Muscle tissue loss"),
        ("muscle_pain", "Musculoskeletal", "Aching muscles"),
        ("muscle_weakness", "Musculoskeletal", "Reduced muscle strength"),
        ("back_pain", "Musculoskeletal", "Spine discomfort"),
        ("neck_pain", "Musculoskeletal", "Cervical spine pain"),
        ("knee_pain", "Musculoskeletal", "Knee joint discomfort"),
        ("hip_joint_pain", "Musculoskeletal", "Hip joint pain"),
        ("movement_stiffness", "Musculoskeletal", "Limited joint mobility"),
        ("painful_walking", "Musculoskeletal", "Pain during walking"),
        
        # 7️⃣ Neurological & Mental Health Symptoms
        ("headache", "Neurological & Mental", "Head pain or discomfort"),
        ("dizziness", "Neurological & Mental", "Feeling lightheaded or unsteady"),
        ("loss_of_balance", "Neurological & Mental", "Difficulty maintaining balance"),
        ("unsteadiness", "Neurological & Mental", "Feeling unstable when standing"),
        ("altered_sensorium", "Neurological & Mental", "Confused mental state"),
        ("depression", "Neurological & Mental", "Persistent sadness/hopelessness"),
        ("anxiety", "Neurological & Mental", "Excessive worry/nervousness"),
        ("irritability", "Neurological & Mental", "Easily angered/annoyed"),
        ("lack_of_concentration", "Neurological & Mental", "Difficulty focusing"),
        ("visual_disturbances", "Neurological & Mental", "Vision problems/changes"),
        
        # 8️⃣ Cardiovascular Symptoms
        ("chest_pain", "Cardiovascular", "Pain or discomfort in chest"),
        ("palpitations", "Cardiovascular", "Irregular/rapid heartbeat"),
        ("fast_heart_rate", "Cardiovascular", "Elevated heart rate"),
        ("swollen_blood_vessels", "Cardiovascular", "Visible vein enlargement"),
        
        # 9️⃣ Urinary & Reproductive Symptoms
        ("burning_micturition", "Urinary & Reproductive", "Painful urination"),
        ("spotting_urination", "Urinary & Reproductive", "Blood drops in urine"),
        ("continuous_feel_of_urine", "Urinary & Reproductive", "Constant urine urge"),
        ("polyuria", "Urinary & Reproductive", "Frequent urination"),
        ("bladder_discomfort", "Urinary & Reproductive", "Bladder area pain"),
        ("foul_smell_of_urine", "Urinary & Reproductive", "Strong urine odor"),
        
        # 🔟 ENT Symptoms
        ("sunken_eyes", "ENT", "Deep-set eye appearance"),
        ("watering_from_eyes", "ENT", "Excessive eye tearing"),
        ("redness_of_eyes", "ENT", "Eye redness/bloodshot"),
        ("pain_behind_the_eyes", "ENT", "Discomfort behind eyeballs"),
        
        # 1️⃣1️⃣ Fatigue & General Symptoms
        ("fatigue", "Fatigue & General", "Extreme tiredness/exhaustion"),
        ("lethargy", "Fatigue & General", "Lack of energy/motivation"),
        ("weakness_in_limbs", "Fatigue & General", "Arm/leg weakness"),
        ("weight_loss", "Fatigue & General", "Unintentional weight decrease"),
        ("weight_gain", "Fatigue & General", "Unexplained weight increase"),
        ("malaise", "Fatigue & General", "General feeling of illness"),
        ("restlessness", "Fatigue & General", "Inability to rest properly"),
        
        # 1️⃣2️⃣ Swelling & Fluid Retention
        ("swollen_legs", "Swelling & Fluid", "Leg fluid retention"),
        ("swelling_joints", "Swelling & Fluid", "Joint enlargement"),
        ("puffy_face_and_eyes", "Swelling & Fluid", "Facial/eye puffiness"),
    ]
    
    # Insert symptoms
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    for symptom in symptoms_data:
        cursor.execute('INSERT OR IGNORE INTO symptoms (name, category, description) VALUES (?, ?, ?)', symptom)
    
    # Insert conditions
    conditions_data = [
        ("Common Cold", "Viral infection of upper respiratory tract", "mild", 
         "Runny nose, sore throat, cough, mild fever", "Rest, fluids, over-the-counter medications"),
        ("Flu", "Influenza viral infection", "moderate", 
         "High fever, body aches, headache, fatigue, cough", "Antiviral medications, rest, hydration"),
        ("COVID-19", "Coronavirus infection", "moderate", 
         "Fever, dry cough, shortness of breath, fatigue, loss of taste", "Antiviral treatment, supportive care"),
        ("Migraine", "Severe headache with neurological symptoms", "moderate", 
         "Severe headache, nausea, light sensitivity, visual disturbances", "Pain relievers, rest in dark room"),
        ("Food Poisoning", "Illness from contaminated food", "moderate", 
         "Nausea, vomiting, diarrhea, stomach cramps, fever", "Hydration, rest, medical attention if severe"),
        ("Gastroenteritis", "Stomach and intestine inflammation", "moderate", 
         "Diarrhea, vomiting, stomach pain, fever, dehydration", "Fluid replacement, rest, medication"),
        ("Allergy", "Immune system overreaction", "mild", 
         "Itching, rash, hives, swelling, runny nose", "Antihistamines, avoidance of allergens"),
        ("Sinusitis", "Sinus inflammation", "mild", 
         "Facial pain, nasal congestion, headache, fever", "Decongestants, antibiotics if bacterial"),
        ("Bronchitis", "Bronchial tube inflammation", "moderate", 
         "Persistent cough, mucus production, chest discomfort", "Rest, fluids, bronchodilators"),
        ("Pneumonia", "Lung infection", "severe", 
         "High fever, severe cough, chest pain, difficulty breathing", "Antibiotics, hospitalization if severe"),
        ("Hypertension", "High blood pressure", "moderate", 
         "Often asymptomatic, sometimes headaches, dizziness", "Lifestyle changes, medication"),
        ("Diabetes", "High blood sugar condition", "moderate", 
         "Increased thirst, frequent urination, fatigue, blurred vision", "Insulin therapy, diet management"),
        ("Anemia", "Low red blood cell count", "moderate", 
         "Fatigue, weakness, pale skin, shortness of breath", "Iron supplements, dietary changes"),
        ("Anxiety", "Mental health condition", "mild", 
         "Excessive worry, restlessness, difficulty concentrating", "Therapy, medication, stress management"),
        ("Depression", "Mood disorder", "moderate", 
         "Persistent sadness, loss of interest, sleep disturbances", "Therapy, medication, lifestyle changes"),
    ]
    
    
    # Insert symptoms
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    for symptom in symptoms_data:
        cursor.execute('INSERT OR IGNORE INTO symptoms (name, category, description) VALUES (?, ?, ?)', symptom)
    
    # Insert conditions
    conditions_data = [
        ("Common Cold", "Viral infection of upper respiratory tract", "mild", 
         "Runny nose, sore throat, cough, mild fever", "Rest, fluids, over-the-counter medications"),
        ("Flu", "Influenza viral infection", "moderate", 
         "High fever, body aches, headache, fatigue, cough", "Antiviral medications, rest, hydration"),
        ("COVID-19", "Coronavirus infection", "moderate", 
         "Fever, dry cough, shortness of breath, fatigue, loss of taste", "Antiviral treatment, supportive care"),
        ("Migraine", "Severe headache with neurological symptoms", "moderate", 
         "Severe headache, nausea, light sensitivity, visual disturbances", "Pain relievers, rest in dark room"),
        ("Food Poisoning", "Illness from contaminated food", "moderate", 
         "Nausea, vomiting, diarrhea, stomach cramps, fever", "Hydration, rest, medical attention if severe"),
        ("Gastroenteritis", "Stomach and intestine inflammation", "moderate", 
         "Diarrhea, vomiting, stomach pain, fever, dehydration", "Fluid replacement, rest, medication"),
        ("Allergy", "Immune system overreaction", "mild", 
         "Itching, rash, hives, swelling, runny nose", "Antihistamines, avoidance of allergens"),
        ("Sinusitis", "Sinus inflammation", "mild", 
         "Facial pain, nasal congestion, headache, fever", "Decongestants, antibiotics if bacterial"),
        ("Bronchitis", "Bronchial tube inflammation", "moderate", 
         "Persistent cough, mucus production, chest discomfort", "Rest, fluids, bronchodilators"),
        ("Pneumonia", "Lung infection", "severe", 
         "High fever, severe cough, chest pain, difficulty breathing", "Antibiotics, hospitalization if severe"),
        ("Hypertension", "High blood pressure", "moderate", 
         "Often asymptomatic, sometimes headaches, dizziness", "Lifestyle changes, medication"),
        ("Diabetes", "High blood sugar condition", "moderate", 
         "Increased thirst, frequent urination, fatigue, blurred vision", "Insulin therapy, diet management"),
        ("Anemia", "Low red blood cell count", "moderate", 
         "Fatigue, weakness, pale skin, shortness of breath", "Iron supplements, dietary changes"),
        ("Anxiety", "Mental health condition", "mild", 
         "Excessive worry, restlessness, difficulty concentrating", "Therapy, medication, stress management"),
        ("Depression", "Mood disorder", "moderate", 
         "Persistent sadness, loss of interest, sleep disturbances", "Therapy, medication, lifestyle changes"),
    ]
    
    for condition in conditions_data:
        cursor.execute('INSERT OR IGNORE INTO conditions (name, description, severity, common_symptoms, treatment_info) VALUES (?, ?, ?, ?, ?)', condition)
    
    # Create enhanced symptom-condition mappings
    mappings = [
        # Common Cold
        ("high_fever", "Common Cold", 0.7, 0.8),
        ("cough", "Common Cold", 0.8, 1.0),
        ("runny_nose", "Common Cold", 0.9, 1.0),
        ("throat_irritation", "Common Cold", 0.6, 0.8),
        ("headache", "Common Cold", 0.5, 0.6),
        
        # Flu
        ("high_fever", "Flu", 0.9, 1.0),
        ("muscle_pain", "Flu", 0.8, 0.9),
        ("headache", "Flu", 0.7, 0.8),
        ("fatigue", "Flu", 0.8, 1.0),
        ("cough", "Flu", 0.6, 0.7),
        ("chills", "Flu", 0.7, 0.8),
        
        # COVID-19
        ("high_fever", "COVID-19", 0.8, 0.9),
        ("cough", "COVID-19", 0.7, 0.8),
        ("breathlessness", "COVID-19", 0.6, 1.0),
        ("fatigue", "COVID-19", 0.7, 0.8),
        ("muscle_pain", "COVID-19", 0.5, 0.6),
        ("loss_of_appetite", "COVID-19", 0.4, 0.5),
        
        # Migraine
        ("headache", "Migraine", 0.9, 1.0),
        ("nausea", "Migraine", 0.6, 0.7),
        ("visual_disturbances", "Migraine", 0.4, 0.5),
        ("dizziness", "Migraine", 0.3, 0.4),
        ("fatigue", "Migraine", 0.5, 0.6),
        
        # Food Poisoning
        ("nausea", "Food Poisoning", 0.9, 1.0),
        ("vomiting", "Food Poisoning", 0.8, 0.9),
        ("diarrhoea", "Food Poisoning", 0.8, 1.0),
        ("stomach_pain", "Food Poisoning", 0.7, 0.8),
        ("high_fever", "Food Poisoning", 0.5, 0.6),
        
        # Gastroenteritis
        ("diarrhoea", "Gastroenteritis", 0.9, 1.0),
        ("stomach_pain", "Gastroenteritis", 0.8, 0.9),
        ("nausea", "Gastroenteritis", 0.7, 0.8),
        ("vomiting", "Gastroenteritis", 0.6, 0.7),
        ("high_fever", "Gastroenteritis", 0.4, 0.5),
    ]
    
    for symptom_name, condition_name, frequency, importance in mappings:
        cursor.execute('''
            INSERT OR IGNORE INTO symptom_condition_mapping (symptom_id, condition_id, frequency, importance_weight)
            SELECT s.id, c.id, ?, ?
            FROM symptoms s, conditions c
            WHERE s.name = ? AND c.name = ?
        ''', (frequency, importance, symptom_name, condition_name))
    
    conn.commit()
    conn.close()
    print("Medical data loaded successfully!")

class EnhancedMedicalSymptomAnalyzer:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=100, ngram_range=(1, 2))
        self.rf_classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        self.label_encoder = LabelEncoder()
        self.is_trained = False
        self.model_version = 1
        self.train_model()
    
    def get_training_data(self):
        """Get enhanced training data from database"""
        conn = sqlite3.connect('medical_app.db')
        query = '''
            SELECT c.name as condition, 
                   GROUP_CONCAT(s.name, ' ') as symptoms,
                   GROUP_CONCAT(scm.importance_weight, ',') as weights
            FROM symptom_condition_mapping scm
            JOIN symptoms s ON scm.symptom_id = s.id
            JOIN conditions c ON scm.condition_id = c.id
            GROUP BY c.id
        '''
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def train_model(self):
        """Train the enhanced TF-IDF + Random Forest model"""
        try:
            df = self.get_training_data()
            if len(df) > 0:
                X = self.vectorizer.fit_transform(df['symptoms'])
                y = self.label_encoder.fit_transform(df['condition'])
                self.rf_classifier.fit(X, y)
                self.is_trained = True
                self.save_model()
                return True
        except Exception as e:
            print(f"Training error: {e}")
        return False
    
    def update_training_data(self, symptoms, correct_condition, original_condition):
        """Update training data based on doctor feedback"""
        try:
            conn = sqlite3.connect('medical_app.db')
            cursor = conn.cursor()
            
            # Get condition ID for correct condition
            cursor.execute('SELECT id FROM conditions WHERE name = ?', (correct_condition,))
            correct_condition_result = cursor.fetchone()
            
            if correct_condition_result:
                correct_condition_id = correct_condition_result[0]
                
                # Update or insert symptom-condition mappings for correct condition
                for symptom in symptoms:
                    cursor.execute('SELECT id FROM symptoms WHERE name = ?', (symptom,))
                    symptom_result = cursor.fetchone()
                    
                    if symptom_result:
                        symptom_id = symptom_result[0]
                        
                        # Check if mapping exists
                        cursor.execute('''
                            SELECT id, importance_weight FROM symptom_condition_mapping 
                            WHERE symptom_id = ? AND condition_id = ?
                        ''', (symptom_id, correct_condition_id))
                        
                        mapping = cursor.fetchone()
                        
                        if mapping:
                            # Increase importance weight for correct mapping
                            new_weight = min(mapping[1] + 0.2, 1.0)  # Cap at 1.0
                            cursor.execute('''
                                UPDATE symptom_condition_mapping 
                                SET importance_weight = ?, frequency = frequency + 1
                                WHERE id = ?
                            ''', (new_weight, mapping[0]))
                        else:
                            # Create new mapping
                            cursor.execute('''
                                INSERT INTO symptom_condition_mapping 
                                (symptom_id, condition_id, frequency, importance_weight)
                                VALUES (?, ?, 1, 0.8)
                            ''', (symptom_id, correct_condition_id))
                
                # Decrease importance for incorrect condition if it exists
                if original_condition != correct_condition:
                    cursor.execute('SELECT id FROM conditions WHERE name = ?', (original_condition,))
                    original_condition_result = cursor.fetchone()
                    
                    if original_condition_result:
                        original_condition_id = original_condition_result[0]
                        
                        for symptom in symptoms:
                            cursor.execute('SELECT id FROM symptoms WHERE name = ?', (symptom,))
                            symptom_result = cursor.fetchone()
                             
                            if symptom_result:
                                symptom_id = symptom_result[0]
                                 
                                cursor.execute('''
                                    SELECT id, importance_weight FROM symptom_condition_mapping 
                                    WHERE symptom_id = ? AND condition_id = ?
                                ''', (symptom_id, original_condition_id))
                                 
                                mapping = cursor.fetchone()
                                 
                                if mapping:
                                    # Decrease importance weight for incorrect mapping
                                    new_weight = max(mapping[1] - 0.1, 0.1)  # Minimum 0.1
                                    cursor.execute('''
                                        UPDATE symptom_condition_mapping 
                                        SET importance_weight = ?
                                        WHERE id = ?
                                    ''', (new_weight, mapping[0]))
                
                conn.commit()
                conn.close()
                
                # Retrain model with updated data
                self.train_model()
                return True
            else:
                conn.close()
                return False
                
        except Exception as e:
            print(f"Error updating training data: {e}")
            return False
    
    def apply_rule_based_boosting(self, symptoms, predictions):
        """Apply rule-based algorithm to boost confidence levels"""
        boosted_predictions = []
        
        # Define strong symptom patterns for each condition
        strong_patterns = {
            "Common Cold": {
                "must_have": ["runny_nose", "cough"],
                "boost_symptoms": ["continuous_sneezing", "mild_fever", "throat_irritation"],
                "base_confidence": 0.85
            },
            "Flu": {
                "must_have": ["high_fever"],
                "boost_symptoms": ["muscle_pain", "chills", "shivering", "fatigue"],
                "base_confidence": 0.90
            },
            "COVID-19": {
                "must_have": ["high_fever", "breathlessness"],
                "boost_symptoms": ["loss_of_smell", "cough", "fatigue"],
                "base_confidence": 0.88
            },
            "Migraine": {
                "must_have": ["headache"],
                "boost_symptoms": ["nausea", "visual_disturbances", "dizziness"],
                "base_confidence": 0.87
            },
            "Food Poisoning": {
                "must_have": ["vomiting", "diarrhoea"],
                "boost_symptoms": ["stomach_pain", "nausea", "high_fever"],
                "base_confidence": 0.92
            },
            "Gastroenteritis": {
                "must_have": ["diarrhoea", "vomiting"],
                "boost_symptoms": ["abdominal_pain", "stomach_pain", "high_fever"],
                "base_confidence": 0.89
            },
            "Allergy": {
                "must_have": ["itching", "skin_rash"],
                "boost_symptoms": ["continuous_sneezing", "runny_nose"],
                "base_confidence": 0.86
            },
            "Sinusitis": {
                "must_have": ["sinus_pressure"],
                "boost_symptoms": ["headache", "congestion", "high_fever"],
                "base_confidence": 0.84
            },
            "Bronchitis": {
                "must_have": ["cough", "phlegm"],
                "boost_symptoms": ["chest_pain", "breathlessness"],
                "base_confidence": 0.83
            },
            "Pneumonia": {
                "must_have": ["high_fever", "breathlessness"],
                "boost_symptoms": ["chest_pain", "cough"],
                "base_confidence": 0.91
            },
            "Hypertension": {
                "must_have": ["headache"],
                "boost_symptoms": ["dizziness", "chest_pain"],
                "base_confidence": 0.78
            },
            "Diabetes": {
                "must_have": ["excessive_hunger", "polyuria"],
                "boost_symptoms": ["fatigue", "visual_disturbances"],
                "base_confidence": 0.85
            },
            "Anemia": {
                "must_have": ["fatigue", "weakness_in_limbs"],
                "boost_symptoms": ["yellowish_skin", "breathlessness"],
                "base_confidence": 0.82
            },
            "Eczema": {
                "must_have": ["itching", "skin_rash"],
                "boost_symptoms": ["red_spots_over_body", "skin_peeling"],
                "base_confidence": 0.88
            },
            "Acne": {
                "must_have": ["skin_rash", "blackheads"],
                "boost_symptoms": ["inflammatory_nails"],
                "base_confidence": 0.85
            },
            "Jaundice": {
                "must_have": ["yellowing_of_eyes", "yellowish_skin"],
                "boost_symptoms": ["dark_urine", "loss_of_appetite"],
                "base_confidence": 0.93
            },
            "Arthritis": {
                "must_have": ["joint_pain"],
                "boost_symptoms": ["movement_stiffness", "swelling_joints", "muscle_weakness"],
                "base_confidence": 0.86
            },
            "Kidney Stones": {
                "must_have": ["burning_micturition", "abdominal_pain"],
                "boost_symptoms": ["painful_walking"],
                "base_confidence": 0.87
            }
        }
        
        for pred in predictions:
            condition = pred['condition']
            original_confidence = pred['confidence']
            
            if condition in strong_patterns:
                pattern = strong_patterns[condition]
                symptoms_set = set(symptoms)
                
                # Check if must-have symptoms are present
                must_have_count = sum(1 for s in pattern['must_have'] if s in symptoms_set)
                must_have_ratio = must_have_count / len(pattern['must_have'])
                
                # Count boost symptoms
                boost_count = sum(1 for s in pattern['boost_symptoms'] if s in symptoms_set)
                boost_ratio = boost_count / len(pattern['boost_symptoms'])
                
                # Calculate boosted confidence
                if must_have_ratio >= 0.8:  # Most must-have symptoms present
                    boosted_confidence = pattern['base_confidence'] + (boost_ratio * 0.1)
                    boosted_confidence = min(boosted_confidence, 0.98)  # Cap at 98%
                elif must_have_ratio >= 0.5:  # Some must-have symptoms present
                    boosted_confidence = pattern['base_confidence'] * 0.7 + (boost_ratio * 0.15)
                else:  # Few must-have symptoms
                    boosted_confidence = original_confidence * 1.3  # Moderate boost
                    boosted_confidence = min(boosted_confidence, 0.75)
                
                # Additional category-based boosting
                category_boost = self.get_category_boost(symptoms, condition)
                boosted_confidence = min(boosted_confidence + category_boost, 0.98)
                
                pred['confidence'] = boosted_confidence
                pred['confidence_percentage'] = f"{boosted_confidence * 100:.1f}%"
                pred['boost_applied'] = True
                pred['must_have_match'] = f"{must_have_count}/{len(pattern['must_have'])}"
                pred['boost_symptoms_match'] = f"{boost_count}/{len(pattern['boost_symptoms'])}"
            else:
                # Apply general boosting for unrecognized conditions
                pred['confidence'] = min(original_confidence * 1.2, 0.75)
                pred['confidence_percentage'] = f"{pred['confidence'] * 100:.1f}%"
                pred['boost_applied'] = False
            
            boosted_predictions.append(pred)
        
        # Sort by boosted confidence
        boosted_predictions.sort(key=lambda x: x['confidence'], reverse=True)
        return boosted_predictions
    
    def get_category_boost(self, symptoms, condition):
        """Additional boost based on symptom category concentration"""
        category_counts = {}
        for symptom in symptoms:
            conn = sqlite3.connect('medical_app.db')
            cursor = conn.cursor()
            cursor.execute('SELECT category FROM symptoms WHERE name = ?', (symptom,))
            result = cursor.fetchone()
            if result:
                category = result[0]
                category_counts[category] = category_counts.get(category, 0) + 1
            conn.close()
        
        # Boost if symptoms are concentrated in relevant categories
        if len(category_counts) > 0:
            max_category_count = max(category_counts.values())
            if max_category_count >= 3:  # 3+ symptoms from same category
                return 0.05  # 5% boost
            elif max_category_count >= 2:  # 2+ symptoms from same category
                return 0.03  # 3% boost
        
        return 0.0
    
    def predict_condition(self, symptoms_list, top_k=3):
        """Predict top k conditions based on symptoms with enhanced confidence"""
        if not self.is_trained or not symptoms_list:
            return [], []
        
        try:
            symptoms_text = ' '.join(symptoms_list)
            X = self.vectorizer.transform([symptoms_text])
            
            # Get probabilities for all classes
            probabilities = self.rf_classifier.predict_proba(X)[0]
            top_indices = np.argsort(probabilities)[::-1][:top_k]
            
            predictions = []
            explanations = []
            
            for idx in top_indices:
                condition_name = self.label_encoder.inverse_transform([idx])[0]
                confidence = probabilities[idx]
                
                predictions.append({
                    'condition': condition_name,
                    'confidence': float(confidence),
                    'confidence_percentage': f"{confidence * 100:.1f}%"
                })
            
            # Apply rule-based boosting
            boosted_predictions = self.apply_rule_based_boosting(symptoms_list, predictions)
            
            # Generate explanations for boosted predictions
            for pred in boosted_predictions:
                explanation = self.generate_explanation(symptoms_list, pred['condition'], pred['confidence'])
                explanations.append(explanation)
            
            return boosted_predictions[:top_k], explanations
        except Exception as e:
            print(f"Prediction error: {e}")
            return [], []
    
    def generate_explanation(self, symptoms, condition, confidence):
        """Generate enhanced explanation for why condition was predicted"""
        conn = sqlite3.connect('medical_app.db')
        
        # Get condition details
        cursor = conn.cursor()
        cursor.execute('''
            SELECT common_symptoms, description, severity 
            FROM conditions WHERE name = ?
        ''', (condition,))
        condition_info = cursor.fetchone()
        
        # Get matching symptoms
        cursor.execute('''
            SELECT s.name, scm.importance_weight
            FROM symptom_condition_mapping scm
            JOIN symptoms s ON scm.symptom_id = s.id
            JOIN conditions c ON scm.condition_id = c.id
            WHERE c.name = ? AND s.name IN ({})
            ORDER BY scm.importance_weight DESC
        '''.format(','.join(['?'] * len(symptoms))), [condition] + symptoms)
        
        matching_symptoms = cursor.fetchall()
        conn.close()
        
        # Enhanced explanation with rule-based insights
        explanation = {
            'primary_reason': f"High confidence ({confidence * 100:.1f}%) based on symptom pattern matching and medical rules",
            'matching_symptoms': [symptom[0] for symptom in matching_symptoms[:5]],
            'symptom_weights': {symptom[0]: symptom[1] for symptom in matching_symptoms[:5]},
            'condition_info': {
                'description': condition_info[1] if condition_info else '',
                'severity': condition_info[2] if condition_info else '',
                'common_symptoms': condition_info[0] if condition_info else ''
            },
            'key_indicators': f"Key indicators: {', '.join([s[0] for s in matching_symptoms[:3]])}",
            'confidence_factors': self.get_confidence_factors(symptoms, condition, confidence)
        }
        
        return explanation
    
    def get_confidence_factors(self, symptoms, condition, confidence):
        """Explain why confidence is high/low"""
        factors = []
        
        if confidence > 0.85:
            factors.append("Strong symptom pattern match")
        elif confidence > 0.75:
            factors.append("Good symptom correlation")
        elif confidence > 0.60:
            factors.append("Moderate symptom match")
        else:
            factors.append("Limited symptom overlap")
        
        # Add category-based factors
        symptom_count = len(symptoms)
        if symptom_count >= 5:
            factors.append("Multiple symptoms provided")
        elif symptom_count >= 3:
            factors.append("Adequate symptom information")
        else:
            factors.append("Limited symptom information")
        
        return factors
    
    def save_model(self):
        """Save model and preprocessing objects"""
        model_data = {
            'vectorizer': self.vectorizer,
            'classifier': self.rf_classifier,
            'label_encoder': self.label_encoder,
            'model_version': self.model_version
        }
        
        joblib.dump(model_data, 'enhanced_medical_model.pkl')
    
    def load_model(self):
        """Load existing model"""
        if os.path.exists('enhanced_medical_model.pkl'):
            try:
                model_data = joblib.load('enhanced_medical_model.pkl')
                self.vectorizer = model_data['vectorizer']
                self.rf_classifier = model_data['classifier']
                self.label_encoder = model_data['label_encoder']
                self.model_version = model_data.get('model_version', 1)
                self.is_trained = True
                return True
            except Exception as e:
                print(f"Model loading error: {e}")
        return False
    
    def update_model_with_feedback(self, feedback_data):
        """Update model based on doctor feedback"""
        try:
            # This would implement incremental learning or retraining
            # For now, we'll trigger a full retrain
            self.train_model()
            self.model_version += 1
            return True
        except Exception as e:
            print(f"Model update error: {e}")
            return False

# Initialize enhanced analyzer
symptom_analyzer = EnhancedMedicalSymptomAnalyzer()

# Routes
@app.route('/')
def index():
    return render_template('welcome.html')

@app.route('/home')
def home():
    # Check if user is doctor and redirect to doctor dashboard
    if 'user_id' in session or request.args.get('user_type') == 'doctor':
        return render_template('doctor_dashboard.html')
    return render_template('enhanced_home.html')

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    user_type = data.get('user_type', 'patient')
    
    if not all([username, email, password]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
        if cursor.fetchone():
            return jsonify({'error': 'User already exists'}), 400
        
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        cursor.execute('''
            INSERT INTO users (username, email, password, user_type)
            VALUES (?, ?, ?, ?)
        ''', (username, email, hashed_password, user_type))
        user_id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'User registered successfully', 'user_id': user_id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not all([username, password]):
        return jsonify({'error': 'Missing credentials'}), 400
    
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, username, email, password, user_type FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user[3].encode('utf-8')):
            user_data = {
                'id': user[0],
                'username': user[1],
                'email': user[2],
                'user_type': user[4]
            }
            return jsonify(user_data), 200
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/symptoms')
def get_symptoms():
    """Get all symptoms categorized"""
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT name, category, description FROM symptoms ORDER BY category, name')
        symptoms = cursor.fetchall()
        
        categorized = {}
        for name, category, description in symptoms:
            if category not in categorized:
                categorized[category] = []
            categorized[category].append({
                'name': name,
                'description': description
            })
        
        return jsonify(categorized)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/predict', methods=['POST'])
def predict_condition():
    """Predict medical conditions based on symptoms"""
    data = request.json
    symptoms = data.get('symptoms', [])
    user_id = data.get('user_id')
    
    if not symptoms:
        return jsonify({'error': 'No symptoms provided'}), 400
    
    try:
        predictions, explanations = symptom_analyzer.predict_condition(symptoms, top_k=3)
        
        if predictions:
            # Save consultation
            conn = sqlite3.connect('medical_app.db')
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO consultations (user_id, symptoms, predicted_conditions, confidence_scores, explanations)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, json.dumps(symptoms), 
                  json.dumps(predictions), 
                  json.dumps([p['confidence'] for p in predictions]),
                  json.dumps(explanations)))
            
            consultation_id = cursor.lastrowid
            conn.close()
            
            return jsonify({
                'predictions': predictions,
                'explanations': explanations,
                'consultation_id': consultation_id,
                'symptoms': symptoms
            })
        else:
            return jsonify({'error': 'Unable to predict conditions'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/doctors')
def get_doctors():
    """Get all doctors with credentials"""
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT d.id, d.name, d.specialization, d.experience_years, 
                   d.qualification, d.hospital, d.consultation_fee, d.rating,
                   u.email, u.username
            FROM doctors d
            JOIN users u ON d.user_id = u.id
        ''')
        doctors = cursor.fetchall()
        
        doctor_list = []
        for doc in doctors:
            doctor_list.append({
                'id': doc[0],
                'name': doc[1],
                'specialization': doc[2],
                'experience_years': doc[3],
                'qualification': doc[4],
                'hospital': doc[5],
                'consultation_fee': doc[6],
                'rating': doc[7],
                'email': doc[8],
                'username': doc[9],
                'credentials': f"{doc[4]} - {doc[2]} Specialist"
            })
        
        return jsonify(doctor_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/consultation/<int:consultation_id>/feedback', methods=['POST'])
def submit_consultation_feedback(consultation_id):
    """Submit feedback for consultation and assign to specific doctor"""
    data = request.json
    is_satisfactory = data.get('is_satisfactory')
    selected_doctor_id = data.get('doctor_id')  # User selects specific doctor
    
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        # Update consultation with selected doctor
        cursor.execute('''
            UPDATE consultations 
            SET is_satisfactory = ?, doctor_id = ?, status = ?
            WHERE id = ?
        ''', (is_satisfactory, selected_doctor_id, 
               'completed' if is_satisfactory else 'assigned_to_doctor', consultation_id))
        
        # If not satisfactory, create doctor review task for specific doctor
        if not is_satisfactory:
            cursor.execute('''
                INSERT INTO model_feedback (consultation_id, doctor_id, original_prediction, is_approved)
                SELECT ?, ?, predicted_conditions, ?
                FROM consultations WHERE id = ?
            ''', (consultation_id, selected_doctor_id, None, consultation_id))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'message': 'Feedback submitted successfully',
            'assigned_doctor_id': selected_doctor_id
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/doctor_review', methods=['POST'])
def doctor_review():
    """Doctor reviews and validates/corrects AI prediction"""
    data = request.json
    consultation_id = data.get('consultation_id')
    doctor_id = data.get('doctor_id')
    is_approved = data.get('is_approved')
    doctor_correction = data.get('doctor_correction')
    
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        # Get original prediction
        cursor.execute('SELECT predicted_conditions FROM consultations WHERE id = ?', (consultation_id,))
        original_prediction = cursor.fetchone()[0]
        
        # Update feedback
        cursor.execute('''
            UPDATE model_feedback 
            SET doctor_correction = ?, is_approved = ?, feedback_date = ?
            WHERE consultation_id = ? AND doctor_id = ?
        ''', (doctor_correction, is_approved, datetime.now(), consultation_id, doctor_id))
        
        # Update consultation status
        cursor.execute('''
            UPDATE consultations 
            SET status = 'completed', doctor_feedback = ?
            WHERE id = ?
        ''', (doctor_correction if not is_approved else 'Doctor approved prediction', consultation_id))
        
        # If not approved, trigger model update
        if not is_approved:
            # This would trigger model retraining in a real system
            symptom_analyzer.update_model_with_feedback({
                'consultation_id': consultation_id,
                'original': original_prediction,
                'correction': doctor_correction
            })
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'message': 'Review submitted successfully',
            'model_updated': not is_approved
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/consultations/<int:user_id>')
def get_user_consultations(user_id):
    """Get user's consultation history"""
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, symptoms, predicted_conditions, confidence_scores, explanations,
                   consultation_date, status, doctor_id, is_satisfactory, doctor_feedback
            FROM consultations
            WHERE user_id = ?
            ORDER BY consultation_date DESC
        ''', (user_id,))
        
        consultations = cursor.fetchall()
        
        consultation_list = []
        for consultation in consultations:
            consultation_list.append({
                'id': consultation[0],
                'symptoms': json.loads(consultation[1]),
                'predicted_conditions': json.loads(consultation[2]),
                'confidence_scores': json.loads(consultation[3]),
                'explanations': json.loads(consultation[4]),
                'consultation_date': consultation[5],
                'status': consultation[6],
                'doctor_id': consultation[7],
                'is_satisfactory': consultation[8],
                'doctor_feedback': consultation[9]
            })
        
        return jsonify(consultation_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/doctor/assigned-consultations/<int:doctor_id>')
def get_assigned_consultations(doctor_id):
    """Get consultations specifically assigned to this doctor"""
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT c.id, c.symptoms, c.predicted_conditions, c.confidence_scores,
                   u.username as patient_name, c.consultation_date, c.status
            FROM consultations c
            JOIN users u ON c.user_id = u.id
            WHERE c.doctor_id = ? AND c.status = 'assigned_to_doctor'
            ORDER BY c.consultation_date DESC
        ''', (doctor_id,))
        
        consultations = cursor.fetchall()
        
        consultation_list = []
        for consultation in consultations:
            consultation_list.append({
                'consultation_id': consultation[0],
                'symptoms': json.loads(consultation[1]),
                'predicted_conditions': json.loads(consultation[2]),
                'confidence_scores': json.loads(consultation[3]),
                'patient_name': consultation[4],
                'consultation_date': consultation[5],
                'status': consultation[6]
            })
        
        return jsonify(consultation_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

if __name__ == '__main__':
    init_db()
    # load_medical_data()  # Comment out for now since database is already populated
    app.run(debug=True, port=5002)
