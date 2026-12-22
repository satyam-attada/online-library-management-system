from datetime import timedelta
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render,redirect,get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_http_methods,require_POST
from .models import Book,Member,Loan
from .forms import BookForm,MemberForm,LoanForm

def librarian_required(view):
    @login_required
    @wraps(view)
    def wrapper(request,*args,**kwargs):
        if not request.user.is_staff:raise PermissionDenied
        return view(request,*args,**kwargs)
    return wrapper

@librarian_required
def dashboard(request):
    active=Loan.objects.filter(returned_on__isnull=True)
    return render(request,'dashboard.html',{'books':Book.objects.count(),'members':Member.objects.filter(active=True).count(),'active':active.count(),'overdue':active.filter(due_on__lt=timezone.localdate()).count(),'recent':Loan.objects.select_related('book','member')[:8]})

@librarian_required
def catalog(request):
    q=request.GET.get('q','').strip()
    books=Book.objects.all().order_by('title')
    if q:books=books.filter(Q(title__icontains=q)|Q(author__icontains=q)|Q(isbn__icontains=q)|Q(category__icontains=q))
    return render(request,'catalog.html',{'books':books,'q':q})

@librarian_required
def members(request):
    q=request.GET.get('q','').strip()
    records=Member.objects.all().order_by('name')
    if q:records=records.filter(Q(name__icontains=q)|Q(member_id__icontains=q))
    return render(request,'members.html',{'members':records,'q':q})

@librarian_required
@require_http_methods(['GET','POST'])
def book_form(request,pk=None):
    book=get_object_or_404(Book,pk=pk) if pk else None
    form=BookForm(request.POST or None,instance=book)
    if request.method=='POST' and form.is_valid():
        form.save();messages.success(request,'Book saved.');return redirect('catalog')
    return render(request,'form.html',{'form':form,'heading':'Edit book' if book else 'Add book'})

@librarian_required
@require_http_methods(['GET','POST'])
def member_form(request,pk=None):
    member=get_object_or_404(Member,pk=pk) if pk else None
    form=MemberForm(request.POST or None,instance=member)
    if request.method=='POST' and form.is_valid():
        form.save();messages.success(request,'Member saved.');return redirect('members')
    return render(request,'form.html',{'form':form,'heading':'Edit member' if member else 'Add member'})

@librarian_required
@require_http_methods(['GET','POST'])
def issue(request):
    form=LoanForm(request.POST or None,initial={'book':request.GET.get('book')})
    if request.method=='POST' and form.is_valid():
        with transaction.atomic():
            book=Book.objects.select_for_update().get(pk=form.cleaned_data['book'].pk)
            member=Member.objects.select_for_update().get(pk=form.cleaned_data['member'].pk)
            if not member.active:form.add_error('member','Member is inactive.')
            elif book.available_copies<=0:form.add_error('book','No copies are currently available.')
            else:
                today=timezone.localdate()
                Loan.objects.create(book=book,member=member,issued_on=today,due_on=today+timedelta(days=14))
                messages.success(request,'Book issued successfully.');return redirect('loans')
    return render(request,'form.html',{'form':form,'heading':'Issue book','hint':'Loan period: 14 days. Demonstration fine: ₹5 per overdue day.'})

@librarian_required
def loans(request):
    mode=request.GET.get('status','active')
    records=Loan.objects.select_related('book','member')
    if mode=='active':records=records.filter(returned_on__isnull=True)
    elif mode=='overdue':records=records.filter(returned_on__isnull=True,due_on__lt=timezone.localdate())
    elif mode=='returned':records=records.filter(returned_on__isnull=False)
    return render(request,'loans.html',{'loans':records,'mode':mode})

@librarian_required
@require_POST
def return_book(request,pk):
    with transaction.atomic():
        loan=get_object_or_404(Loan.objects.select_for_update(),pk=pk)
        if loan.returned_on is None:
            loan.returned_on=timezone.localdate();loan.save(update_fields=['returned_on'])
            messages.success(request,f'Book returned. Final overdue fine: ₹{loan.fine}.')
        else:messages.info(request,'This book has already been returned.')
    return redirect('loans')
