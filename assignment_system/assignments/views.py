from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm, AssignmentForm, SubmissionForm
from .models import Assignment, Submission, Profile
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data.get('role')
            user.profile.role = role
            user.profile.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'assignments/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('assignment_list')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'assignments/login.html')

@login_required
def user_logout(request):
    logout(request)
    return redirect('login')

@login_required
def assignment_list(request):
    profile = request.user.profile
    if profile.role == 'teacher':
        # Teacher sees their assignments
        assignments = Assignment.objects.filter(created_by=request.user).order_by('due_date')
    else:
        # Student sees all assignments sorted by earliest due date (Greedy)
        assignments = Assignment.objects.all().order_by('due_date')
        # For each assignment, get submission status for this student
        submissions = Submission.objects.filter(student=request.user)
        submitted_assignment_ids = submissions.values_list('assignment_id', flat=True)
        # Prepare status dictionary: assignment_id => status
        status = {}
        for assignment in assignments:
            status[assignment.id] = 'Submitted' if assignment.id in submitted_assignment_ids else 'Pending'
        return render(request, 'assignments/assignment_list.html', {'assignments': assignments, 'status': status})

    return render(request, 'assignments/assignment_list.html', {'assignments': assignments})

@login_required
def assignment_create(request):
    if request.user.profile.role != 'teacher':
        messages.error(request, 'Only teachers can create assignments')
        return redirect('assignment_list')

    if request.method == 'POST':
        form = AssignmentForm(request.POST)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.created_by = request.user
            assignment.save()
            messages.success(request, 'Assignment created successfully')
            return redirect('assignment_list')
    else:
        form = AssignmentForm()
    return render(request, 'assignments/assignment_form.html', {'form': form})

@login_required
def assignment_edit(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    if request.user != assignment.created_by:
        messages.error(request, 'You cannot edit this assignment')
        return redirect('assignment_list')

    if request.method == 'POST':
        form = AssignmentForm(request.POST, instance=assignment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Assignment updated successfully')
            return redirect('assignment_list')
    else:
        form = AssignmentForm(instance=assignment)
    return render(request, 'assignments/assignment_form.html', {'form': form})

@login_required
def assignment_delete(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    if request.user != assignment.created_by:
        messages.error(request, 'You cannot delete this assignment')
        return redirect('assignment_list')

    if request.method == 'POST':
        assignment.delete()
        messages.success(request, 'Assignment deleted successfully')
        return redirect('assignment_list')
    return render(request, 'assignments/assignment_confirm_delete.html', {'assignment': assignment})

@login_required
def submit_assignment(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)

    # Check if student already submitted
    if Submission.objects.filter(assignment=assignment, student=request.user).exists():
        messages.info(request, 'You have already submitted this assignment')
        return redirect('assignment_list')

    if request.method == 'POST':
        form = SubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.assignment = assignment
            submission.student = request.user
            submission.save()
            messages.success(request, 'Assignment submitted successfully')
            return redirect('assignment_list')
    else:
        form = SubmissionForm()

    return render(request, 'assignments/submit_assignment.html', {'form': form, 'assignment': assignment})

@login_required
def student_submissions(request):
    student = request.user
    submissions = Submission.objects.filter(student=student).select_related('assignment').order_by('-submitted_at')

    return render(request, 'assignments/student_submissions.html', {'submissions': submissions})

@login_required
def teacher_submissions(request):
    # Assuming teacher is logged in
    teacher = request.user
    
    # Get assignments created by this teacher
    assignments = Assignment.objects.filter(created_by=teacher).order_by('-due_date')

    # Create a dict with assignment as key and related submissions as values
    assignment_submissions = {}
    for assignment in assignments:
        submissions = Submission.objects.filter(assignment=assignment).select_related('student')
        assignment_submissions[assignment] = submissions

    return render(request, 'assignments/teacher_submissions.html', {
        'assignment_submissions': assignment_submissions,
    })

@login_required
def student_dashboard(request):
    assignments = Assignment.objects.all().order_by('due_date')  # Greedy: earliest deadline first

    submitted_assignments = Submission.objects.filter(student=request.user).values_list('assignment_id', flat=True)
    
    status_dict = {}
    for assignment in assignments:
        status_dict[assignment.id] = 'Submitted' if assignment.id in submitted_assignments else 'Pending'

    return render(request, 'assignments/student_dashboard.html', {
        'assignments': assignments,
        'status': status_dict,
    })

