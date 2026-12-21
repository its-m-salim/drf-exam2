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
from django.db.models import Q
from rest_framework.pagination import PageNumberPagination
from django.core.paginator import Paginator
from django.utils import timezone


class PaginationClass(PageNumberPagination):
    page_size = 5



class CategoryViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

  



class EventsCrateList(generics.ListCreateAPIView):


    permission_classes = [IsAuthenticated, IsOrganizerOrReadOnly]
    
    serializer_class = EventSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]

    filterset_fields = ['category', 'address', 'ticket_price']

    search_fields = ['caption', 'name']

    ordering_fields = ['ticket_price', 'start_time']
    ordering = ['-start_time']

    pagination_class = PaginationClass
    def get_queryset(self):
        if self.request.user.groups.filter(name='Organizer').exists():
            return Events.objects.filter(
                Q(is_published=True) | Q(owner=self.request.user)
            ).distinct()
        return Events.objects.filter(is_published=True)



    def perform_create(self, serializer):

        serializer.save(owner = self.request.user)



class EventDetail(generics.RetrieveUpdateDestroyAPIView):

    def get_queryset(self):
        if self.request.user.groups.filter(name='Organizer').exists():
            return Events.objects.filter(
                Q(is_published=True) | Q(owner=self.request.user)
            ).distinct()
        return Events.objects.filter(is_published=True)


    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated,   IsOwnerOrReadonly]








    

# class EventList(generics.ListAPIView):

#     permission_classes = [IsAuthenticated]
#     queryset = Events.objects.all()
#     serializer_class = EventSerializer
#     filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]

#     filterset_fields = ['category', 'address', 'ticket_price', 'created_at']

#     search_fields = ['caption', 'name']

#     ordering_fields = ['ticket_price', 'created_at']
#     ordering = ['-created_at']

#     pagination_class = PaginationClass



class OrderView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        event = get_object_or_404(Events, pk =pk)

        serializer = OrderSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)

        if event.status == 'complete':
            return Response({'error': "you cant order completed event"} ,status=status.HTTP_400_BAD_REQUEST)

        tickets = int(serializer.validated_data['tickets'])

        if not event.is_published:
            return Response({'error': 'you cant order unpublished event'}, status=status.HTTP_400_BAD_REQUEST)

        if event.start_time <= timezone.now() or event.status == 'complete':
            return Response({'error': 'you cant order tickets for this event'}, status=status.HTTP_400_BAD_REQUEST)


        event.total_tickets -= tickets
        event.save()
        
        order = serializer.save(user=request.user,  event=event, total_price=tickets * event.ticket_price)

        return Response(
            {'message': 'order create success', 'result': OrderSerializer(order).data},
            status=status.HTTP_201_CREATED
        )

      
    def get(self, request, pk):
        event = get_object_or_404(Events, pk = pk)

        serializer = EventSerializer(event)

        return Response(serializer.data, status=status.HTTP_200_OK)





class OrdersView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.groups.filter(name='Organizer').exists():
            orders = Orders.objects.filter(
                Q(event__owner=request.user) | Q(user=request.user)).distinct()
        else:
            orders = Orders.objects.filter(user=request.user)


        is_active = request.query_params.get('is_active')
        if is_active in ('true', 'false'):
            orders = orders.filter(is_active=(is_active == 'true'))

        ordering = request.query_params.get('ordering')
        if ordering in ('created_at', '-created_at'):
            orders = orders.order_by(ordering)


        page_num = request.query_params.get('get', 1)
        rows = request.query_params.get('rows', 4)
        paginator = Paginator(orders, rows)
        page = paginator.get_page(page_num)

        queryset = page.object_list

        serializer = OrderSerializer(queryset, many = True)

        return Response(serializer.data, status=200)






class CancelOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Orders.objects.select_related('event'), pk=pk)

        if order.user_id != request.user.id:
            return Response({'error': 'you cannot cancel this order'}, status=status.HTTP_403_FORBIDDEN)
        
        if not order.is_active:
            return Response({'error': 'order is already cancelled'}, status=status.HTTP_400_BAD_REQUEST)
        
        updated = Orders.objects.filter(pk=order.pk, is_active=True).update(is_active=False)
        
        if not updated:
            return Response({'error': 'order is already cancelled'}, status=status.HTTP_400_BAD_REQUEST)
        
        
        event = get_object_or_404(Events, pk = order.event_id)
        event.total_tickets += order.tickets
        event.save()

        return Response({'message': 'order cancelled'}, status=status.HTTP_200_OK)
