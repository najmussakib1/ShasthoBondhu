from django.shortcuts import render,redirect
from django.http import JsonResponse
from django.contrib.auth.models import User
from .models import Profile,appointment,ambulance_appointment,DailyActivity,MedicineOrder,Pathology_book
from django.contrib.auth import login,authenticate,logout
import joblib
import json
import numpy as np
import pandas as pd
from rapidfuzz import process
from datetime import date,datetime

selected = ['Common Cold', 'Migraine', 'Typhoid', 'Pneumonia', 'Jaundice', 'Asthma','Dengue','Allergy','GERD','Heart attack']

disease_specialty_mapping = {
    'Common Cold': 'General Physician',
    'Migraine': 'Neurologist',
    'Typhoid': 'Infectious Disease Specialist',
    'Pneumonia': 'Pulmonologist',
    'Jaundice': 'Hepatologist',
    'Asthma': 'Pulmonologist',
    'Dengue': 'Infectious Disease Specialist',
    'Allergy': 'Allergist',
    'GERD': 'Gastroenterologist',
    'Heart attack': 'Cardiologist',
    "default":'General Physician'
}
doctors_list = [
    {"name": "Dr. Ahsan Ullah", "speciality": "General Physician", "experience": 8},
    {"name": "Dr. Nazmul Haque", "speciality": "Cardiologist", "experience": 12},
    {"name": "Dr. Fatema Akhtar", "speciality": "Gastroenterologist", "experience": 10},
    {"name": "Dr. Sadikur Rahman", "speciality": "General Physician", "experience": 7},
    {"name": "Dr. Asma Binte Azad", "speciality": "Neurologist", "experience": 6},
    {"name": "Dr. Mazharul Islam", "speciality": "Pulmonologist", "experience": 15},
    {"name": "Dr. Roushan Ara", "speciality": "Infectious Disease Specialist", "experience": 9},
    {"name": "Dr. Md. Saiful Islam", "speciality": "Allergist", "experience": 11},
    {"name": "Dr. Sultana Kamal", "speciality": "Hepatologist", "experience": 14},
    {"name": "Dr. Rashed Chowdhury", "speciality": "Cardiologist", "experience": 13},
    {"name": "Dr. Humayun Kabir", "speciality": "Neurologist", "experience": 10},
    {"name": "Dr. Farhana Nasrin", "speciality": "General Physician", "experience": 8},
    {"name": "Dr. Mahbub Alam", "speciality": "Pulmonologist", "experience": 9},
    {"name": "Dr. Sabrina Yasmin", "speciality": "Allergist", "experience": 6},
    {"name": "Dr. Md. Tarek Aziz", "speciality": "Infectious Disease Specialist", "experience": 7},
    {"name": "Dr. Rubaiyat Hossain", "speciality": "Hepatologist", "experience": 12},
    {"name": "Dr. Samia Tasnim", "speciality": "Gastroenterologist", "experience": 11},
    {"name": "Dr. Habibullah Khan", "speciality": "Cardiologist", "experience": 14},
    {"name": "Dr. Amina Sultana", "speciality": "Pulmonologist", "experience": 10},
    {"name": "Dr. Azizul Karim", "speciality": "General Physician", "experience": 15},
    {"name": "Dr. Nasrin Rahman", "speciality": "Allergist", "experience": 9},
    {"name": "Dr. Nurul Islam", "speciality": "Infectious Disease Specialist", "experience": 8},
    {"name": "Dr. Shaheen Alam", "speciality": "Neurologist", "experience": 7},
    {"name": "Dr. Shayla Tahmina", "speciality": "General Physician", "experience": 10},
    {"name": "Dr. Md. Khaled Hasan", "speciality": "Cardiologist", "experience": 16},
    {"name": "Dr. Tanvir Hossain", "speciality": "Hepatologist", "experience": 12},
    {"name": "Dr. Afroza Khan", "speciality": "Gastroenterologist", "experience": 9},
    {"name": "Dr. Moshiur Rahman", "speciality": "Pulmonologist", "experience": 11},
    {"name": "Dr. Rumana Haque", "speciality": "Allergist", "experience": 13},
    {"name": "Dr. Imran Hossain", "speciality": "General Physician", "experience": 10}
]


def match_disease(user_input, known_list, cutoff=60):
    """
    Fuzzy matches user input with known diseases list.
    Returns the best match or None if no match above the cutoff score.
    """
    match = process.extractOne(user_input, known_list, score_cutoff=cutoff)
    if match:
        return match[0]  # return the best match string
    return None

model = joblib.load("mainapp/disease_predictor_model.pkl")
symptoms = joblib.load("mainapp/symptom_list.pkl")

def match_symptom(user_symptom, known_symptoms, threshold=50):
    match, score, _ = process.extractOne(user_symptom, known_symptoms)
    if score >= threshold:
        print(match)
        return match
    return None
def predict_disease(user_input):
    # Convert all to lowercase and match
    user_input = [s.lower().strip() for s in user_input]
    matched = [match_symptom(s, symptoms) for s in user_input]
    matched = [m for m in matched if m]  # remove None
    
    # Create input vector
    input_data = [1 if symptom in matched else 0 for symptom in symptoms]
    
    # Predict
    prediction = model.predict([input_data])[0]
    return prediction
df = pd.read_csv("mainapp/Disease precaution.csv")

# Function to get precautions for a disease
def get_precautions(disease_name):
    # Case-insensitive search
    row = df[df['Disease'].str.lower() == disease_name.lower()]
    
    if not row.empty:
        # Extract precautions from columns Precaution_1 to Precaution_4
        precautions = row[['Precaution_1', 'Precaution_2', 'Precaution_3', 'Precaution_4']].values.flatten()
        # Remove NaN or empty values
        precautions = [p for p in precautions if pd.notna(p) and p != '']
        return precautions
    else:
        return ["Disease not found"]
    

# Create your views here.
def home(request):
    return render(request,'home.html',{'msg':request.GET.get('message')})
def detect(request,symptoms):
    symptoms_list = symptoms.split(',')
    print(symptoms_list)
    disease = predict_disease(symptoms_list)
    caut = get_precautions(disease)
    return JsonResponse({'disease':disease,'symptoms_submitted':symptoms,'precautions':caut})

def registeruser(request):
    if request.user.is_authenticated:
        return redirect('/')
    else:
        if request.method =='POST':
            name=request.POST.get('name')
            email=request.POST.get('email')
            gender=request.POST.get('gender')
            dob=request.POST.get('dob')
            pw = request.POST.get("password")
            user = User.objects.create_user(username=email, email=email, password=pw, first_name=name)
            blood_group = request.POST.get("bloodgroup")
            # Create profile with additional data
            Profile.objects.create(
                user=user,
                dob=dob,
                gender=gender,
                blood_group=blood_group
            )

            # Log the user in after registration
            login(request, user)

            return redirect('/?message=User creation was successfull!')
        else:
            return render(request,'register.html')
def signinuser(request):
    if request.user.is_authenticated:
        return redirect('/')
    else:
        if request.method =='POST':
            email=request.POST.get('email')
            pw = request.POST.get("password")
            user = authenticate(request, username=email, password=pw)
        
            if user is not None:
                login(request, user)
                return redirect('/?message=Loginsuccesfull!')  # Redirect to home or dashboard
            else:
                return render(request,'signin.html',{"message":'Login Failed'})
        else:
            return render(request,'signin.html')

def signout(request):
    logout(request)
    return redirect('/?message=Logged Out')

def suggestion(request,cycle):
    # age,sleep,weight,height,excercise,smoke 
    lis = [x for x in cycle.split(',') if x.strip() != '']
    suggestions=[]
    if(request.user.is_authenticated):
        profile_data = Profile.objects.get(user = request.user)
        if(profile_data.bmr and profile_data.consumed):
            suggestions.append("You shoud consume "+str(profile_data.bmr)+" KCal and You have taken "+str(profile_data.consumed)+" Till Now!")
    if(float(lis[2])/(float(lis[3])*float(lis[3]))<18):
        suggestions.append("Increase protein consumption for better weight distribution")
    elif(float(lis[2])/(float(lis[3])*float(lis[3]))>=18 and float(lis[2])/(float(lis[3])*float(lis[3]))<24):
        suggestions.append("Maintain this diet for better health")
    else:
        suggestions+="Control your diet and do regular physical excercise for loosing weight"
    if(float(lis[4])<30):
        suggestions.append("Do physical excercise for at least 30 mins a day")
    else:
        suggestions.append("Keep it up. Please continue your physical activity regularly")
    if(float(lis[1])<6):
        suggestions.append("Sleep at least 7 hours a day")
    if(lis[-1]=='yes' or lis[-1]=='occassionally'):
        suggestions.append("Control smoking for better life")
    
    return JsonResponse({'suggestions':suggestions})

def userprofile(request):
    if request.user.is_authenticated:
        profile_data = Profile.objects.get(user = request.user)
        
        today = date.today()
        dob = profile_data.dob
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        foods_json = []
        if profile_data and profile_data.foods:
            try:
                # If already JSON, load it
                foods_json = json.loads(profile_data.foods)
            except json.JSONDecodeError:
                # If old format like "tea=50,coffee=40", convert it
                foods_list = profile_data.foods.split(',')
                for f in foods_list:
                    if '=' in f:
                        name, qty = f.split('=', 1)
                        foods_json.append({'food': name.strip(), 'qty': int(qty.strip())})
        diseases =json.loads( profile_data.disease_history)
        daily_activity, created = DailyActivity.objects.get_or_create(user=request.user, date=today)
        act = 1 if daily_activity.activities else 0
        activities = daily_activity.activities
        activity_durations = {}
        for act in activities:
            start = datetime.strptime(act['start_time'], '%H:%M')
            end = datetime.strptime(act['end_time'], '%H:%M')
            duration_minutes = (end - start).total_seconds() / 60  # duration in minutes
            if act['activity'] in activity_durations:
                activity_durations[act['activity']] += duration_minutes
            else:
                activity_durations[act['activity']] = duration_minutes

        # Prepare for chart
        labels = json.dumps(list(activity_durations.keys()))
        data = [round(v, 2) for v in activity_durations.values()]  # rounded minutes
        context = {
            'profile': profile_data,
            'message': request.GET.get('message'),
            'age': age,
            'diseases':diseases,
            'labels':labels,
            'data':data,
            'daily_activity_exists':act,
            'foods_json': json.dumps(foods_json)  # Send as JSON string to template
        }
        return render(request,'profile.html',context)
    else:
        return redirect('/')
def updateprofile(request):
    if request.user.is_authenticated:
        if request.method =='POST':
            # age = request.POST.get('age')runserver
            gender = request.POST.get('gender')
            blood_group = request.POST.get('blood_group')
            dob = request.POST.get('dob')
            dob = datetime.strptime(dob, '%Y-%m-%d').date()
            sleep_hours = request.POST.get('sleep_hours')
            weight = request.POST.get('weight')
            height = request.POST.get('height')
            exercise_minutes = request.POST.get('exercise_minutes')
            new_disease = request.POST.get("disease").strip()
            smoke = request.POST.get('smoke')
            bp = request.POST.get('bp')
            profile_data = Profile.objects.get(user = request.user)
            profile_data.sleep_hours=sleep_hours
            profile_data.weight=weight
            profile_data.height=height
            profile_data.exercise_minutes=exercise_minutes
            profile_data.smoke=smoke
            profile_data.dob=dob
            profile_data.blood_group=blood_group
            profile_data.gender=gender
            profile_data.bp=bp
            profile_data.bmi = float(profile_data.weight)/(float(profile_data.height)*float(profile_data.height))
            profile_data.save()
            today = date.today()
            age = today.year - profile_data.dob.year - ((today.month, today.day) < (profile_data.dob.month, profile_data.dob.day))
            if(profile_data.gender=='male'):
                profile_data.bmr = (10*float(profile_data.weight))+(6.25*float(profile_data.height)*100)-(5*age)+5
            else:
                profile_data.bmr = (10*float(profile_data.weight))+(6.25*float(profile_data.height)*100)-(5*age)-161
            profile_data.save()
            if new_disease:
                disease_list = json.loads(profile_data.disease_history)
                if new_disease not in disease_list:
                    match =match_disease(new_disease,selected)
                    if match:
                        disease_list.append(match)
                    else:
                        disease_list.append(new_disease)
                    profile_data.disease_history = json.dumps(disease_list)
                    profile_data.save()
            return redirect('/profile/?message=Updated')
        else:
            return redirect('/')
    else:
        return redirect('/')
food_df = pd.read_csv("mainapp/Indian_Food_Nutrition_Processed.csv")


def calculate_calories(request, food):
    if not request.user.is_authenticated:
        return redirect('/')

    try:
        food_list = food.split(',')
        total_calories = 0
        nutrient_breakdown = {
            'Carbohydrates (g)': 0,
            'Protein (g)': 0,
            'Fats (g)': 0,
            'Sodium (mg)': 0,
        }
        matched_foods = []

        # Prepare list of dish names for fuzzy matching
        dish_names = food_df['Dish Name'].tolist()
        dish_names_lower = [d.lower() for d in dish_names]

        for item in food_list:
            try:
                # Expecting format: "dish=quantity"
                if '=' not in item:
                    matched_foods.append({
                        'input': item,
                        'note': 'Invalid format, expected "dish=quantity"'
                    })
                    continue

                dish_name, qty = item.split('=')
                dish_name_clean = dish_name.strip().lower()
                qty = float(qty.strip())

                # Fuzzy match
                match_tuple = process.extractOne(
                    dish_name_clean,
                    dish_names_lower,
                    score_cutoff=50
                )

                if not match_tuple:
                    matched_foods.append({
                        'input': dish_name,
                        'match_found': False,
                        'quantity': qty,
                        'note': 'No close match found'
                    })
                    continue

                match, score, idx = match_tuple
                original_match = dish_names[idx]
                print(original_match,qty)
                row = food_df[food_df['Dish Name'] == original_match].iloc[0]
                row.fillna(0)
                calories_per_100 = row['Calories (kcal)']
                print(calories_per_100)
                total_calories += calories_per_100 * (qty / 100)

                matched_foods.append({
                    'input': dish_name,
                    'match': original_match,
                    'quantity': qty,
                    'calories_added': round(calories_per_100 * (qty / 100), 2),
                    'similarity': score
                })

            except Exception as e:
                matched_foods.append({
                    'input': item,
                    'note': f'Failed to parse or match: {str(e)}'
                })
                continue
        profile_data = Profile.objects.get(user=request.user)
        profile_data.foods = food
        profile_data.consumed += total_calories
        profile_data.save()
        response_data = {
            'total_calories': round(total_calories, 2),
            'details': matched_foods,
        }

        return JsonResponse(response_data, safe=False)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

def doctors(request,diseases):
    diseases_row = json.loads(diseases)
    main_row =[]
    for i in diseases_row:
        match = match_disease(i,selected)
        if match:
            main_row.append(disease_specialty_mapping[match])
        else:
            main_row.append(disease_specialty_mapping['default'])
    recommended_doctors = sorted([doc for doc in doctors_list if doc["speciality"] in main_row],key=lambda x: x["experience"],reverse=True)
    print(recommended_doctors)
    return render(request,'recommended_doc.html',{'recommended_doctors':recommended_doctors})


def bookapp(request,name):
    if request.user.is_authenticated:
        app = appointment(user = request.user,doctor = name)
        app.save()
        return render(request,"congrats.html")
    else:
        if request.method =='POST':
            phone = request.POST.get('phone')
            app = appointment(phone = phone,doctor = name)
            app.save()
            return render(request,'congrats.html')
        else:
            return redirect('/')
def bookambulance(request):
    if request.user.is_authenticated:
        app = ambulance_appointment(user = request.user)
        app.save()
        return render(request,"congrats.html")
    else:
        if request.method =='POST':
            phone = request.POST.get('phone')
            name = request.POST.get('name')
            app = ambulance_appointment(phone = phone,patient = name)
            app.save()
            return render(request,'congrats.html')
        else:
            return redirect('/')
def chat(request):
    return render(request,'chat.html')

def add_activity(request):
    if request.user.is_authenticated:
        if request.method=='POST':
            today = date.today()
        # Get or create daily activity for this user
        daily_activity, created = DailyActivity.objects.get_or_create(user=request.user, date=today)

        # Get JSON data from hidden input
        activities_json = request.POST.get("activities", "[]")
        try:
            activities = json.loads(activities_json)
        except json.JSONDecodeError:
            activities = []

        # Save activities as JSONField
        daily_activity.activities = activities
        daily_activity.save()

        return redirect("/profile/?message=Activities Added!")
        return redirect('/')
    else:
        return redirect('/')
    
medicines_for_diseases = {
    'Common Cold': ['Paracetamol', 'Cetirizine', 'Ambroxol', 'Vitamin C'],
    'Migraine': ['Sumatriptan', 'Ibuprofen', 'Naproxen', 'Propranolol'],
    'Typhoid': ['Ciprofloxacin', 'Azithromycin', 'Ceftriaxone'],
    'Pneumonia': ['Amoxicillin', 'Azithromycin', 'Cefixime', 'Levofloxacin'],
    'Jaundice': ['Lactulose', 'Ursodeoxycholic Acid', 'Vitamin K', 'Silymarin (liver support)'],
    'Asthma': ['Salbutamol Inhaler', 'Budesonide Inhaler', 'Montelukast', 'Theophylline'],
    'Dengue': ['Paracetamol (for fever)', 'ORS Solution', 'Vitamin C', 'Papaya Leaf Extract (supportive)'],
    'Allergy': ['Cetirizine', 'Loratadine', 'Fexofenadine', 'Levocetirizine'],
    'GERD': ['Omeprazole', 'Pantoprazole', 'Ranitidine', 'Domperidone'],
    'Heart attack': ['Aspirin', 'Atorvastatin', 'Nitroglycerin', 'Clopidogrel'],
}
def medicine(request):
    allmeds = set()
    reco =[]
    for meds in medicines_for_diseases.values():
        allmeds.update(meds)
    if request.user.is_authenticated:
        profile_data = Profile.objects.get(user = request.user)
        diseases = json.loads(profile_data.disease_history)
        for d in diseases:
            meds = medicines_for_diseases.get(d, [])
            reco.extend(meds)
        reco = list(set(reco))
    context = {
        'recommended_medicines': reco,
        'all_medicines': list(allmeds),
    }
    return render(request,'medicine.html',context)

def search(request):
    allmeds = set()
    reco =[]
    for meds in medicines_for_diseases.values():
        allmeds.update(meds)
    if request.user.is_authenticated:
        profile_data = Profile.objects.get(user = request.user)
        diseases = json.loads(profile_data.disease_history)
        for d in diseases:
            meds = medicines_for_diseases.get(d, [])
            reco.extend(meds)
        reco = list(set(reco))
    query = request.POST.get('query','').lower()
    results = [med for med in allmeds if query in med.lower()]
    context = {
        'recommended_medicines': reco,
        'all_medicines': results,
        'search':1,
    }
    return render(request,'medicine.html',context)

def order(request,medname):
    name = request.POST.get('name')
    phone = request.POST.get('phone')
    Address = request.POST.get('address')
    med = MedicineOrder(name=name,phone=phone,Address=Address,MedicineName=medname)
    med.save()
    return render(request,'congrats.html')

pathology_tests = [
    "Complete Blood Count (CBC)",
    "Erythrocyte Sedimentation Rate",
    "C-Reactive Protein (CRP)",
    "Widal Test",
    "Typhoid IgM/IgG Antibody Test",
    "Dengue NS1 Antigen Test",
    "Dengue IgM Antibody Test",
    "Liver Function Test (LFT)",
    "Serum Bilirubin",
    "Pulmonary Function Test (PFT)",
    "Arterial Blood Gas (ABG) Analysis",
    "Chest X-Ray",
    "Electrocardiogram (ECG)",
    "Troponin-I Test",
    "Lipid Profile",
    "Serum Amylase",
    "Immunoglobulin E (IgE) Test",
    "Upper GI Endoscopy",
    "Stool Occult Blood Test",
    "Serum Electrolytes"
]

def pathology(request):
    context = {
        "tests":pathology_tests,
    }
    return render(request,"pathology.html",context)
def path_search(request):
    query = request.POST.get('query','').lower()
    results = [med for med in pathology_tests if query in med.lower()]
    context={
        "tests":results,
        'search':query
    }
    return render(request,'pathology.html',context)

def pathology_book(request,name):
    if request.method=="POST":
        pat_name = request.POST.get('name')
        phone = request.POST.get('phone')
        date = request.POST.get('date')
        center = request.POST.get('center')
        path = Pathology_book(testname=name,name=pat_name,center=center,phone=phone,date=date)
        path.save()
        context = {
        "tests":pathology_tests,
        'msg':'Congrats! your appointment No. is :2'
    }
        return render(request,'pathology.html',context)
    else:
        return redirect('/')
from google import genai
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# Set your OpenAI API key here
key ="AIzaSyA71o5aY_ZgCC-_ssqLLNcnlq5AlbiO_xk"

@csrf_exempt
def healthbot(request):
    if request.method == "POST":
        prompt = request.POST.get("message", "")

        if not prompt:
            return JsonResponse({"reply": "Please enter a question."})
        client = genai.Client(api_key=key)

        response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt,
)
        return JsonResponse({"reply":response.text})
        
def updatemedi(request):
    if request.user.is_authenticated:
        if request.method=="POST":
            breakfast= request.POST.get('breakfast')
            Lunch= request.POST.get('Lunch')
            Dinner= request.POST.get('Dinner')
            profile_data = Profile.objects.get(user=request.user)
            profile_data.medication_break=breakfast
            profile_data.medication_lunch=Lunch
            profile_data.medication_dinner=Dinner
            profile_data.save()
            return redirect('/profile/?message=Medication Routine Updated!')
        else:
            return redirect('/')
    else:
        return redirect('/')

def consult(request):
    if request.user.is_authenticated:
        return render(request,"consult.html")
    else:
        return redirect('/')

def goals(request):
    if request.user.is_authenticated:
        return render(request,"goals.html")
    else:
        return redirect('/')
def about(request):
    return render(request,'about.html')