from rest_framework.serializers import ModelSerializer
from .models import*


class EventSerializer(ModelSerializer):
    class Meta:
        model = Events
        fields = '__all__'
        read_only_fields = ['owner']


class CategorySerializer(ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class OrderSerializer(ModelSerializer):
    class Meta:
        model = Orders
        fields = '__all__'
        read_only_fields = ['user', 'event', 'total_price', 'created_at', 'is_active']

