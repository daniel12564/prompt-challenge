from django.shortcuts import render, redirect
from django.contrib.auth import logout


def register_view(request):
    return render(request, 'register.html')

def login_view(request):
    logout(request)
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login_view')

def prompts_view(request):
    return render(request, 'prompts.html')

def similar_view(request):
    return render(request, 'similar.html')
