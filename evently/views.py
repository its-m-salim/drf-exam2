from django.shortcuts import render, get_object_or_404
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.viewsets import ModelViewSet
from .models import *
from .serializers import *
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from .permissions import *
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.views import APIView

from rest_framework.pagination import PageNumberPagination



class PaginationClass(PageNumberPagination):
    page_size = 5



class CategoryViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

  



class EventsCrateList(generics.CreateAPIView):


    # permission_classes = [IsAuthenticated, IsOrganizer]
    queryset = Events.objects.all()
    serializer_class = EventSerializer


    def perform_create(self, serializer):

        if serializer.validated_data['start_time'] > serializer.validated_data['end_time']:
            return Response({'error': "start time cant be after end time"}, status=status.HTTP_400_BAD_REQUEST)

        serializer.save(owner = self.request.user)

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]

        elif self.request.method =='POST':
            return [IsAuthenticated(), IsOrganizer()]






class EventList(generics.ListAPIView):

    permission_classes = [IsAuthenticated]
    queryset = Events.objects.all()
    serializer_class = EventSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]

    filterset_fields = ['category', 'address', 'ticket_price', 'created_at']

    search_fields = ['caption', 'name']

    ordering_fields = ['ticket_price', 'created_at']
    ordering = ['-created_at']

    pagination_class = PaginationClass



class OrderView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        event = get_object_or_404(Events, pk =pk)

        serializer = OrderSerializer(data = request.data)

        if event.status == 'complete':
            return Response({'error': "you cant order completed event"} ,status=status.HTTP_400_BAD_REQUEST)

        tickets = int(serializer.validated_data['tickets'])
        if event.total_tickets < tickets:
            return Response({'error': "tickets is not enough for you"}, status=status.HTTP_400_BAD_REQUEST)

        event.total_tickets -= tickets
        event.save()
        serializer.save(user = request.user, event = event, total_price = tickets*event.ticket_price)

        return Response({'message': "order create success", 'result': serializer.data}, status=status.HTTP_200_OK)
        
    def get(self, request, pk):
        event = get_object_or_404(Events, pk = pk)

        serializer = EventSerializer(event)

        return Response(serializer.data, status=status.HTTP_200_OK)



class MyOrdersView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = Orders.objects.filter(user = request.user)
        serializer = OrderSerializer(orders, many = True)

        date = request.query_params.get('date')
        if date:
            orders = orders.order_by(date)

        status = request.query_params.get('status')
        if status:
            orders = orders.filter()

        return Response(serializer.data, status=status.HTTP_200_OK)


