from django.shortcuts import render


def home(request):
    """Simple homepage that links into the users auth area."""
    return render(request, 'index.html')
