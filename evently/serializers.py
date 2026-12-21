from rest_framework.serializers import ModelSerializer
from .models import*
from rest_framework import serializers


class EventSerializer(ModelSerializer):
    def validate(self, attrs):
        start_time = attrs.get('start_time')
        end_time = attrs.get('end_time')

        if start_time and end_time and start_time >= end_time:
            raise serializers.ValidationError({
                'end_time': 'Время окончания должно быть позже времени начала.'
            })

        return attrs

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

