from django.urls import path
from . import views, manage_views as mv

app_name = 'shop'

urlpatterns = [
    path('', views.home, name='home'),
    path('catalog/', views.catalog, name='catalog'),
    path('catalog/<slug:category_slug>/', views.catalog, name='category'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.wishlist_toggle, name='wishlist_toggle'),
    path('info/<slug:slug>/', views.info_page, name='info_page'),

    # Custom admin panel /manage/
    path('manage/', mv.dashboard, name='manage_dashboard'),
    path('manage/products/', mv.products_list, name='manage_products'),
    path('manage/products/new/', mv.product_form, name='manage_product_add'),
    path('manage/products/<int:pk>/', mv.product_form, name='manage_product_edit'),
    path('manage/products/<int:pk>/delete/', mv.product_delete, name='manage_product_delete'),
    path('manage/products/image/<int:pk>/delete/', mv.product_image_delete, name='manage_product_image_delete'),
    path('manage/categories/', mv.categories_list, name='manage_categories'),
    path('manage/categories/new/', mv.category_form, name='manage_category_add'),
    path('manage/categories/<int:pk>/', mv.category_form, name='manage_category_edit'),
    path('manage/categories/<int:pk>/delete/', mv.category_delete, name='manage_category_delete'),
    path('manage/orders/', mv.orders_list, name='manage_orders'),
    path('manage/orders/<int:pk>/', mv.order_detail, name='manage_order_detail'),
    path('manage/reviews/', mv.reviews_list, name='manage_reviews'),
    path('manage/reviews/<int:pk>/reply/', mv.review_reply, name='manage_review_reply'),
    path('manage/reviews/<int:pk>/delete/', mv.review_delete, name='manage_review_delete'),
    path('manage/users/', mv.users_list, name='manage_users'),
    path('manage/users/new/', mv.user_add, name='manage_user_add'),
    path('manage/users/<int:pk>/', mv.user_detail, name='manage_user_detail'),
]
