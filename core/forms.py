from django import forms
from .models import Book,Member,Loan
class BookForm(forms.ModelForm):
    class Meta:
        model=Book
        fields=('isbn','title','author','category','total_copies')
class MemberForm(forms.ModelForm):
    class Meta:
        model=Member
        fields=('member_id','name','email','active')
class LoanForm(forms.Form):
    book=forms.ModelChoiceField(queryset=Book.objects.order_by('title'))
    member=forms.ModelChoiceField(queryset=Member.objects.filter(active=True).order_by('name'))
