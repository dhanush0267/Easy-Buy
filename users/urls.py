from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('admin-page/', views.admin_page, name='admin_page'),
    path('user-page/', views.user_page, name='user_page'),
    path('delete/<int:id>/', views.delete_product, name='delete_product'),
    path("add-to-cart/<int:id>/", views.add_to_cart, name="add_to_cart"),
    path('cart/',views.cart_view,name='cart'),
    path('chat/', views.chat, name='chat'),
]