from django.shortcuts import render

from django.http import HttpResponse

def test_view(request):
    return HttpResponse("<h1>L'projet Pinterest khedam! 🚀</h1><p>HADCHI NADI A KHOUYA.</p>")
