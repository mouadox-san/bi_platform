from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages

from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        role = request.POST.get('role', 'viewer')
        if form.is_valid():
            user = form.save()
            # Update the profile created by signal
            user.profile.role = role
            user.profile.save()
            login(request, user)
            messages.success(request, f"Welcome! Your account was created as {role.title()}")
            return redirect('datasource:list')
    else:
        form = UserCreationForm()
    return render(request, 'users/signup.html', {'form': form, 'roles': UserProfile.ROLE_CHOICES})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('datasource:list')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect('users:login')
