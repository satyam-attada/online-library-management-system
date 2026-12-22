from datetime import timedelta
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from .models import Book,Member,Loan
class LibraryTests(TestCase):
    def setUp(self):
        self.staff=User.objects.create_user('librarian',password='testpass123',is_staff=True)
        self.book=Book.objects.create(isbn='123',title='Python',author='Demo Author',total_copies=1)
        self.member=Member.objects.create(member_id='M1',name='Demo Member')
        self.client.force_login(self.staff)
    def test_pages(self):
        for page in ['dashboard','catalog','members','loans','issue']:
            self.assertEqual(self.client.get(reverse(page)).status_code,200)
        self.assertContains(self.client.get(reverse('catalog'),{'q':'Python'}),'Python')
    def test_issue_capacity_and_return(self):
        data={'book':self.book.pk,'member':self.member.pk}
        self.assertEqual(self.client.post(reverse('issue'),data).status_code,302)
        self.assertEqual(self.book.available_copies,0)
        self.assertEqual(self.client.post(reverse('issue'),data).status_code,200)
        self.assertEqual(Loan.objects.count(),1)
        loan=Loan.objects.get()
        self.assertEqual(self.client.get(reverse('return_book',args=[loan.pk])).status_code,405)
        self.assertEqual(self.client.post(reverse('return_book',args=[loan.pk])).status_code,302)
        self.assertEqual(self.book.available_copies,1)
        self.client.post(reverse('return_book',args=[loan.pk]))
        self.assertEqual(Loan.objects.count(),1)
    def test_fines(self):
        today=timezone.localdate()
        l=Loan.objects.create(book=self.book,member=self.member,issued_on=today-timedelta(days=17),due_on=today-timedelta(days=3))
        self.assertEqual(l.fine,15)
        l.returned_on=today-timedelta(days=1);l.save()
        self.assertEqual(l.fine,10)
    def test_non_staff_forbidden(self):
        self.client.force_login(User.objects.create_user('visitor'))
        self.assertEqual(self.client.get(reverse('dashboard')).status_code,403)
        self.assertEqual(self.client.post(reverse('issue'),{'book':self.book.pk,'member':self.member.pk}).status_code,403)
    def test_add_book(self):
        r=self.client.post(reverse('book_add'),{'isbn':'124','title':'Django','author':'Demo Author','category':'Web','total_copies':2})
        self.assertEqual(r.status_code,302)
        self.assertTrue(Book.objects.filter(isbn='124').exists())
