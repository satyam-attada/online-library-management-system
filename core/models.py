from datetime import timedelta
from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.db.models import Count,Q

def default_due():
    return timezone.localdate()+timedelta(days=14)

class Book(models.Model):
    isbn=models.CharField(max_length=20,unique=True)
    title=models.CharField(max_length=160)
    author=models.CharField(max_length=120)
    category=models.CharField(max_length=80,blank=True)
    total_copies=models.PositiveIntegerField(default=1,validators=[MinValueValidator(1)])
    @property
    def available_copies(self):
        return max(0,self.total_copies-self.loans.filter(returned_on__isnull=True).count())
    def __str__(self):
        return f'{self.title} ({self.isbn})'
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.pk and self.total_copies<self.loans.filter(returned_on__isnull=True).count():
            raise ValidationError({'total_copies':'Cannot reduce stock below the number of active loans.'})

class Member(models.Model):
    member_id=models.CharField(max_length=30,unique=True)
    name=models.CharField(max_length=120)
    email=models.EmailField(blank=True)
    active=models.BooleanField(default=True)
    def __str__(self):
        return f'{self.member_id} - {self.name}'

class Loan(models.Model):
    book=models.ForeignKey(Book,on_delete=models.PROTECT,related_name='loans')
    member=models.ForeignKey(Member,on_delete=models.PROTECT,related_name='loans')
    issued_on=models.DateField(default=timezone.localdate)
    due_on=models.DateField(default=default_due)
    returned_on=models.DateField(null=True,blank=True)
    class Meta:
        ordering=['-issued_on','-pk']
        constraints=[
            models.CheckConstraint(condition=Q(due_on__gte=models.F('issued_on')),name='due_after_issue'),
            models.CheckConstraint(condition=Q(returned_on__isnull=True)|Q(returned_on__gte=models.F('issued_on')),name='return_after_issue'),
        ]
    @property
    def fine(self):
        return max(0,((self.returned_on or timezone.localdate())-self.due_on).days)*5
    @property
    def status(self):
        if self.returned_on:return 'Returned'
        return 'Overdue' if self.due_on<timezone.localdate() else 'On loan'
    def __str__(self):
        return f'{self.book.title} / {self.member.name}'
