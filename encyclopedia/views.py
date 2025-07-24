import random
from django.shortcuts import render, redirect
from markdown2 import Markdown
from django import forms
from django.http import HttpResponseRedirect
from django.urls import reverse


from . import util

def convert_md_to_html(title):
    content = util.get_entry(title)
    if content is None:
        return None
    markdowner = Markdown()
    return markdowner.convert(content)

class NewSearchForm(forms.Form):
    query = forms.CharField(label="Search Encyclopedia")

class NewPageForm(forms.Form):
    title = forms.CharField(label="Page Title") 
    content = forms.CharField(widget=forms.Textarea, label="Page Content")

class EditPageForm(forms.Form):
    content = forms.CharField(widget=forms.Textarea, label="")

def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry(request, title):
    html_content = convert_md_to_html(title)
    if html_content is None:
        return render(request, "encyclopedia/error.html", {
            "message": "The requested page was not found."
        })
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": html_content
    })

def search(request):
    query = request.GET.get("q", "").strip()
    entries = util.list_entries()

    if query in entries:
        return redirect("entry", title=query)
    filtered = [entry for entry in entries if query.lower() in entry.lower()]
    return render(request, "encyclopedia/search.html", { "results" : filtered , "query" : query})

def new_page(request):
    if request.method == "POST":
        form = NewPageForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            content = form.cleaned_data["content"]
            if util.get_entry(title):
                return render(request, "encyclopedia/error.html", {
                    "message": "Page already exists."
                })
            util.save_entry(title, content)
            return redirect("entry", title=title)
    return render(request, "encyclopedia/new.html", {
        "form": NewPageForm()
    })

def edit_page(request, title):
    if request.method == "POST":
        form = EditPageForm(request.POST)
        if form.is_valid():
            content = form.cleaned_data["content"]
            util.save_entry(title, content)
            return redirect("entry", title=title)
    else:
        content = util.get_entry(title)
        form = EditPageForm(initial={"content": content})
        return render(request, "encyclopedia/edit.html", {
            "title": title,
            "form": form
        })

def random_page(request):
    entries = util.list_entries()
    if entries:
        random_title = random.choice(entries)
        return redirect("entry", title=random_title)
    return redirect("index")

def create(request):
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")

        if util.get_entry(title):
            return render(request, "encyclopedia/create.html", {
                "error":"A page with this title already exists"
            })

        util.save_entry(title,content)
        return redirect("entry", title=title)
    return render(request, "encyclopedia/create.html")