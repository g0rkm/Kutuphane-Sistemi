from django.urls import path

from . import views

urlpatterns = [
    # Welcome and pages
    path("", views.welcome_maybe, name="welcome"),
    path("loan-return/", views.loan_return_page, name="loan_return"),
    path("books/add/", views.add_book_page, name="add_book"),
    path("books/view/", views.view_books_page, name="view_books"),
    path("actions/loan/", views.action_loan, name="action_loan"),
    path("actions/return/", views.action_return, name="action_return"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("users/", views.user_list_view, name="user_list"),           
    path("users/delete/<int:member_id>/", views.user_delete_view, name="user_delete"),  
    path("books/delete/<str:book_id>/", views.book_delete_view, name="book_delete"),
    path('set-welcome-seen/', views.set_welcome_seen, name='set_welcome_seen'),
    
    # JSON API
    path("api/books/", views.api_list_books, name="api_list_books"),
    path("api/books/create/", views.api_create_book, name="api_create_book"),
    path("api/loans/", views.api_create_loan, name="api_create_loan"),
    path("api/returns/", views.api_create_return, name="api_create_return"),
]
