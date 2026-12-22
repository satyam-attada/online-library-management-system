from django.urls import path
from . import views
urlpatterns=[
 path('',views.dashboard,name='dashboard'),
 path('catalog/',views.catalog,name='catalog'),
 path('catalog/add/',views.book_form,name='book_add'),
 path('catalog/<int:pk>/edit/',views.book_form,name='book_edit'),
 path('members/',views.members,name='members'),
 path('members/add/',views.member_form,name='member_add'),
 path('members/<int:pk>/edit/',views.member_form,name='member_edit'),
 path('loans/',views.loans,name='loans'),
 path('loans/issue/',views.issue,name='issue'),
 path('loans/<int:pk>/return/',views.return_book,name='return_book'),
]
