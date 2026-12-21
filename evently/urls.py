from django.urls import path, include
from .views import*
from rest_framework.routers import DefaultRouter

router = DefaultRouter()

router.register('category', CategoryViewSet)



urlpatterns = [
    path('', EventsCrateList.as_view(), name='events'),
    path('my_orders/', OrdersView.as_view(), name='orders'),
    path('order/<int:pk>/event/', OrderView.as_view(), name='order'),
    path('category/', include(router.urls), name='category'),
    path('events/<int:pk>/', EventDetail.as_view(), name='event'),
    path('order/<int:pk>/cancel/', CancelOrderView.as_view(), name='cancel-order'),

]