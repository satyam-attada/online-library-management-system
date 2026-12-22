from django.contrib import admin
from .models import Book,Member,Loan
@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display=('title','isbn','author','category','total_copies','available_copies')
    search_fields=('title','author','isbn','category')
@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display=('member_id','name','email','active')
    search_fields=('member_id','name','email')
    list_filter=('active',)
@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display=('book','member','issued_on','due_on','returned_on','fine')
    list_filter=('issued_on','due_on','returned_on')
    search_fields=('book__title','member__name')
    def has_add_permission(self,request):return False
    def has_change_permission(self,request,obj=None):return False
    def has_delete_permission(self,request,obj=None):return False
