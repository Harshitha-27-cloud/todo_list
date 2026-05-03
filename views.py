from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView

from .forms import RegisterForm, UserUpdateForm, CustomPasswordResetForm, CustomSetPasswordForm
from .models import Task
from datetime import date 

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registered successfully.")
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, "Invalid email or password.")
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')
    else:
        form = UserUpdateForm(instance=request.user)
    return render(request, 'profile.html', {'form': form})



@login_required
def dashboard(request):
    filter_status = request.GET.get('status')  # completed / pending

    tasks = Task.objects.filter(user=request.user)

    if filter_status == 'completed':
        tasks = tasks.filter(status='Completed')
    elif filter_status == 'pending':
        tasks = tasks.filter(status='Pending')

    context = {
        'tasks': tasks,
        'total': tasks.count(),
        'completed': tasks.filter(status='Completed').count(),
        'pending': tasks.filter(status='Pending').count(),
    }

    return render(request, 'dashboard.html', context)


# Add Task Page
def add_task(request):
    if request.method == "POST":
        Task.objects.create(
            user=request.user,
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            due_date=request.POST.get('due_date'),
            category=request.POST.get('category'),
            priority=request.POST.get('priority'),
        )
        return redirect('dashboard')

    return render(request, 'add_task.html')


def edit_task(request, id):
    task = get_object_or_404(Task, id=id, user=request.user)

    if request.method == "POST":
        task.title = request.POST.get('title')
        task.description = request.POST.get('description')
        task.due_date = request.POST.get('due_date')
        task.category = request.POST.get('category')
        task.priority = request.POST.get('priority')
        task.status = request.POST.get('status')

        task.save()
        return redirect('dashboard')

    return render(request, 'edit_task.html', {'task': task})


def delete_task(request, id):
    task = get_object_or_404(Task, id=id, user=request.user)
    task.delete()
    return redirect('dashboard')


@login_required
def toggle_status(request, id):
    task = get_object_or_404(Task, id=id, user=request.user)

    if task.status == 'Pending':
        task.status = 'Completed'
    else:
        task.status = 'Pending'

    task.save()
    return redirect('dashboard')

