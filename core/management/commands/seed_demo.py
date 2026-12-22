from getpass import getpass
from datetime import timedelta
from django.core.management.base import BaseCommand,CommandError
from django.contrib.auth.models import User
from django.utils import timezone
from core.models import Book,Member,Loan
class Command(BaseCommand):
    help='Create a local demo librarian and fictional catalog/member data.'
    def handle(self,*args,**options):
        password=getpass('Choose a password for demo librarian (8+ characters): ')
        if len(password)<8:raise CommandError('Password must have at least 8 characters.')
        u,created=User.objects.get_or_create(username='demo_librarian',defaults={'is_staff':True,'is_superuser':True})
        if created:u.set_password(password);u.save()
        books=[]
        for isbn,title,author,category,copies in [
            ('DEMO001','Python Project Workbook','Demo Author','Programming',3),
            ('DEMO002','Web Development Lab Guide','Demo Author','Web',2),
            ('DEMO003','Database Practice Handbook','Demo Author','Databases',4),
        ]:
            b,_=Book.objects.get_or_create(isbn=isbn,defaults={'title':title,'author':author,'category':category,'total_copies':copies});books.append(b)
        member,_=Member.objects.get_or_create(member_id='M001',defaults={'name':'Asha Demo','email':'asha@example.invalid'})
        Member.objects.get_or_create(member_id='M002',defaults={'name':'Ravi Demo','email':'ravi@example.invalid'})
        if not Loan.objects.filter(book=books[0],member=member).exists():
            today=timezone.localdate()
            Loan.objects.create(book=books[0],member=member,issued_on=today-timedelta(days=17),due_on=today-timedelta(days=3))
        self.stdout.write(self.style.SUCCESS('Demo ready: demo_librarian. Existing password unchanged.'))
