from django.urls import path, include
from .views import*
from rest_framework.routers import DefaultRouter

# router = DefaultRouter()

# router.register('category', Category)



urlpatterns = [
    path('', EventsCrateList.as_view(), name='events'),
    path('create', EventList.as_view(), name='events_list'),
    path('my_orders/', MyOrdersView.as_view(), name='orders'),
    path('order/<int:pk>/event/', OrderView.as_view(), name='order'),
    # path('category/', include(router.urls), name='category')
]