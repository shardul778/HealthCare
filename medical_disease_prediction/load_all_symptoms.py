import sqlite3

# Create and populate database with ALL symptoms
conn = sqlite3.connect('medical_app.db')
cursor = conn.cursor()

# Create tables
cursor.execute('''
    CREATE TABLE IF NOT EXISTS symptoms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        category TEXT NOT NULL,
        description TEXT
    )
''')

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

# ALL SYMPTOMS IN THEIR RESPECTIVE CLASSES
all_symptoms = [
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

# Insert all symptoms
for symptom in all_symptoms:
    cursor.execute('INSERT OR IGNORE INTO symptoms (name, category, description) VALUES (?, ?, ?)', symptom)

# Medical conditions with comprehensive symptom mappings
conditions_data = [
    ("Common Cold", "Viral infection of upper respiratory tract", "mild", 
     "runny_nose, cough, throat_irritation, mild_fever, sneezing", "Rest, fluids, over-the-counter medications"),
    ("Flu", "Influenza viral infection", "moderate", 
     "high_fever, muscle_pain, headache, fatigue, cough, chills", "Antiviral medications, rest, hydration"),
    ("COVID-19", "Coronavirus infection", "moderate", 
     "high_fever, cough, breathlessness, fatigue, loss_of_smell", "Antiviral treatment, supportive care"),
    ("Migraine", "Severe headache with neurological symptoms", "moderate", 
     "headache, nausea, visual_disturbances, dizziness", "Pain relievers, rest in dark room"),
    ("Food Poisoning", "Illness from contaminated food", "moderate", 
     "nausea, vomiting, diarrhoea, stomach_pain, high_fever", "Hydration, rest, medical attention if severe"),
    ("Gastroenteritis", "Stomach and intestine inflammation", "moderate", 
     "diarrhoea, vomiting, stomach_pain, abdominal_pain, fever", "Fluid replacement, rest, medication"),
    ("Allergy", "Immune system overreaction", "mild", 
     "itching, skin_rash, swelling, runny_nose, continuous_sneezing", "Antihistamines, avoidance of allergens"),
    ("Sinusitis", "Sinus inflammation", "mild", 
     "headache, sinus_pressure, congestion, fever", "Decongestants, antibiotics if bacterial"),
    ("Bronchitis", "Bronchial tube inflammation", "moderate", 
     "cough, phlegm, chest_pain, breathlessness", "Rest, fluids, bronchodilators"),
    ("Pneumonia", "Lung infection", "severe", 
     "high_fever, severe cough, chest_pain, breathlessness", "Antibiotics, hospitalization if severe"),
    ("Hypertension", "High blood pressure", "moderate", 
     "headache, dizziness, chest_pain", "Lifestyle changes, medication"),
    ("Diabetes", "High blood sugar condition", "moderate", 
     "excessive_hunger, frequent_urination, fatigue, visual_disturbances", "Insulin therapy, diet management"),
    ("Anemia", "Low red blood cell count", "moderate", 
     "fatigue, weakness_in_limbs, yellowish_skin, breathlessness", "Iron supplements, dietary changes"),
    ("Anxiety", "Mental health condition", "mild", 
     "anxiety, restlessness, lack_of_concentration, irritability", "Therapy, medication, stress management"),
    ("Depression", "Mood disorder", "moderate", 
     "depression, fatigue, loss_of_appetite, sleep_disturbances", "Therapy, medication, lifestyle changes"),
    ("Eczema", "Skin inflammatory condition", "mild",
     "itching, skin_rash, dry_skin, red_spots_over_body", "Topical steroids, moisturizers"),
    ("Acne", "Skin condition with pimples", "mild",
     "skin_rash, blackheads, inflammatory_nails, oily_skin", "Topical treatments, antibiotics"),
    ("Jaundice", "Liver condition causing yellowing", "moderate",
     "yellowing_of_eyes, yellowish_skin, dark_urine, loss_of_appetite", "Treat underlying liver condition"),
    ("Arthritis", "Joint inflammation", "moderate",
     "joint_pain, movement_stiffness, swelling_joints, muscle_weakness", "Anti-inflammatory medications, physical therapy"),
    ("Kidney Stones", "Urinary tract stones", "moderate",
     "painful_walking, abdominal_pain, burning_micturition, blood_in_urine", "Pain management, hydration, medical procedures"),
]

for condition in conditions_data:
    cursor.execute('INSERT OR IGNORE INTO conditions (name, description, severity, common_symptoms, treatment_info) VALUES (?, ?, ?, ?, ?)', condition)

# Create comprehensive symptom-condition mappings
mappings = [
    # Common Cold
    ("runny_nose", "Common Cold", 0.9, 1.0),
    ("cough", "Common Cold", 0.8, 1.0),
    ("throat_irritation", "Common Cold", 0.7, 0.8),
    ("mild_fever", "Common Cold", 0.6, 0.7),
    ("continuous_sneezing", "Common Cold", 0.8, 0.9),
    ("headache", "Common Cold", 0.5, 0.6),
    
    # Flu
    ("high_fever", "Flu", 0.9, 1.0),
    ("muscle_pain", "Flu", 0.8, 0.9),
    ("headache", "Flu", 0.7, 0.8),
    ("fatigue", "Flu", 0.8, 1.0),
    ("cough", "Flu", 0.6, 0.7),
    ("chills", "Flu", 0.7, 0.8),
    ("shivering", "Flu", 0.6, 0.7),
    
    # COVID-19
    ("high_fever", "COVID-19", 0.8, 0.9),
    ("cough", "COVID-19", 0.7, 0.8),
    ("breathlessness", "COVID-19", 0.9, 1.0),
    ("fatigue", "COVID-19", 0.7, 0.8),
    ("loss_of_smell", "COVID-19", 0.8, 1.0),
    
    # Migraine
    ("headache", "Migraine", 0.9, 1.0),
    ("nausea", "Migraine", 0.7, 0.8),
    ("visual_disturbances", "Migraine", 0.8, 0.9),
    ("dizziness", "Migraine", 0.6, 0.7),
    
    # Food Poisoning
    ("nausea", "Food Poisoning", 0.9, 1.0),
    ("vomiting", "Food Poisoning", 0.8, 0.9),
    ("diarrhoea", "Food Poisoning", 0.9, 1.0),
    ("stomach_pain", "Food Poisoning", 0.8, 0.9),
    ("high_fever", "Food Poisoning", 0.6, 0.7),
    ("abdominal_pain", "Food Poisoning", 0.7, 0.8),
    
    # Gastroenteritis
    ("diarrhoea", "Gastroenteritis", 0.9, 1.0),
    ("vomiting", "Gastroenteritis", 0.7, 0.8),
    ("stomach_pain", "Gastroenteritis", 0.8, 0.9),
    ("abdominal_pain", "Gastroenteritis", 0.7, 0.8),
    ("high_fever", "Gastroenteritis", 0.5, 0.6),
    
    # Allergy
    ("itching", "Allergy", 0.9, 1.0),
    ("skin_rash", "Allergy", 0.8, 0.9),
    ("continuous_sneezing", "Allergy", 0.8, 0.9),
    ("runny_nose", "Allergy", 0.7, 0.8),
    
    # Sinusitis
    ("headache", "Sinusitis", 0.7, 0.8),
    ("sinus_pressure", "Sinusitis", 0.9, 1.0),
    ("congestion", "Sinusitis", 0.8, 0.9),
    ("high_fever", "Sinusitis", 0.5, 0.6),
    
    # Bronchitis
    ("cough", "Bronchitis", 0.9, 1.0),
    ("phlegm", "Bronchitis", 0.8, 0.9),
    ("chest_pain", "Bronchitis", 0.6, 0.7),
    ("breathlessness", "Bronchitis", 0.5, 0.6),
    
    # Pneumonia
    ("high_fever", "Pneumonia", 0.9, 1.0),
    ("cough", "Pneumonia", 0.8, 0.9),
    ("chest_pain", "Pneumonia", 0.7, 0.8),
    ("breathlessness", "Pneumonia", 0.8, 1.0),
    
    # Hypertension
    ("headache", "Hypertension", 0.6, 0.7),
    ("dizziness", "Hypertension", 0.5, 0.6),
    ("chest_pain", "Hypertension", 0.4, 0.5),
    
    # Diabetes
    ("excessive_hunger", "Diabetes", 0.8, 0.9),
    ("polyuria", "Diabetes", 0.9, 1.0),
    ("fatigue", "Diabetes", 0.6, 0.7),
    ("visual_disturbances", "Diabetes", 0.7, 0.8),
    
    # Anemia
    ("fatigue", "Anemia", 0.8, 0.9),
    ("weakness_in_limbs", "Anemia", 0.7, 0.8),
    ("yellowish_skin", "Anemia", 0.6, 0.7),
    ("breathlessness", "Anemia", 0.5, 0.6),
    
    # Eczema
    ("itching", "Eczema", 0.9, 1.0),
    ("skin_rash", "Eczema", 0.8, 0.9),
    ("red_spots_over_body", "Eczema", 0.7, 0.8),
    
    # Acne
    ("skin_rash", "Acne", 0.8, 0.9),
    ("blackheads", "Acne", 0.9, 1.0),
    ("inflammatory_nails", "Acne", 0.5, 0.6),
    
    # Jaundice
    ("yellowing_of_eyes", "Jaundice", 0.9, 1.0),
    ("yellowish_skin", "Jaundice", 0.8, 0.9),
    ("dark_urine", "Jaundice", 0.8, 0.9),
    ("loss_of_appetite", "Jaundice", 0.7, 0.8),
    
    # Arthritis
    ("joint_pain", "Arthritis", 0.9, 1.0),
    ("movement_stiffness", "Arthritis", 0.8, 0.9),
    ("swelling_joints", "Arthritis", 0.7, 0.8),
    ("muscle_weakness", "Arthritis", 0.5, 0.6),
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
print(f'Loaded {len(all_symptoms)} symptoms across 12 categories with comprehensive mappings!')
print('Database ready for TF-IDF + Random Forest predictions!')
