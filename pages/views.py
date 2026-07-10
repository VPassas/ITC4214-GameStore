"""Views for the pages app: About, FAQ and Contact"""
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ContactForm


def about(request):
    """static 'About us' page"""
    return render(request, "pages/about.html")


def faq(request):
    """static 'Frequently asked questions' page"""
    return render(request, "pages/faq.html")


def contact(request):
    """show the contact form. On a valid POST save the message and thank the visitor"""
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()   # stores a ContactMessage the owner can read in the admin
            messages.success(request, "Thanks for reaching out! We'll get back to you soon.")
            return redirect("pages:contact")
    else:
        form = ContactForm()
    return render(request, "pages/contact.html", {"form": form})
