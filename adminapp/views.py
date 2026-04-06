from django.shortcuts import render, redirect
import pytz
import datetime
from .forms import UserForm
from django.contrib.auth.hashers import make_password, check_password
from django.conf import settings
import requests
from .models import useraccount


# Homepage
def adminapphomepage(request):
    return render(request, 'adminapp/projecthomepage.html')


# Printer view
def printer(request):
    user_input = ""
    if request.method == "POST":
        user_input = request.POST.get('klu')
    return render(request, 'adminapp/printer.html', {'klu': user_input})


# Timetable view
def timetable(request):
    return render(request, 'adminapp/timetable.html')


# Timezone view
def timezone1(request):
    current_time = None
    error = None

    if request.method == 'POST':
        klu = request.POST.get('klu')
        try:
            timezone_obj = pytz.timezone(klu)
            current_time = datetime.datetime.now(timezone_obj)
        except:
            error = "Invalid Timezone"

    return render(request, 'adminapp/timezone1.html', {
        'time': current_time,
        'error': error
    })


# Signup view
def signup(request):
    form = UserForm()

    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.password = make_password(form.cleaned_data['password'])
            user.save()
            return redirect('adminapphomepage')
        else:
            print(form.errors)  # Debugging

    return render(request, 'adminapp/signup.html', {'form': form})


# Weather view
def weather1(request):
    weather_data = {}
    error_message = ""

    if request.method == "POST":
        city = request.POST.get('city')

        # ⚠️ Store this in settings.py
        api_key = getattr(settings, 'WEATHER_API_KEY', 'YOUR_API_KEY')

        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

        try:
            response = requests.get(url).json()

            if "main" in response:
                weather_data = {
                    "city": city,
                    "temperature": response["main"]["temp"],
                    "description": response["weather"][0]["description"],
                    "humidity": response["main"]["humidity"]
                }
            else:
                error_message = "Wrong Input / No City Found"

        except:
            error_message = "API Error"

    return render(request, "adminapp/weather1.html", {
        "weather": weather_data,
        "error": error_message
    })


# Login view (renamed to avoid conflict)
def login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            user = useraccount.objects.get(email=email)

            if check_password(password, user.password):
                request.session['user_email'] = user.email
                request.session['user_name'] = user.fname
                return redirect('adminapphomepage')
            else:
                error = "Invalid Password"

        except useraccount.DoesNotExist:
            error = "User not found"

        return render(request, 'adminapp/login.html', {'error': error})

    return render(request, 'adminapp/login.html')


# Logout view
def logout(request):
    request.session.flush()
    return redirect('login')