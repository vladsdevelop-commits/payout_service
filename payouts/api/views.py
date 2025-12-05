from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .serializers import PayoutSerializer, PayoutCreateSerializer
from ..models import Payout
from ..services import PayoutService

class PayoutViewSet(viewsets.ModelViewSet):
    queryset = Payout.objects.all().order_by('-created_at')
    serializer_class = PayoutSerializer
    
    def get_serializer_class(self):
        if self.action == 'create':
            return PayoutCreateSerializer
        return PayoutSerializer
    
    def perform_create(self, serializer):
        """Создание с вызовом сервиса"""
        payout = PayoutService.create_payout(serializer.validated_data)
        serializer.instance = payout
    
    @action(detail=True, methods=['post'])
    def retry(self, request, pk=None):
        """Повторная обработка заявки"""
        payout = self.get_object()
        if payout.status != Payout.Status.FAILED:
            return Response(
                {'error': 'Можно повторить только failed заявки'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from ..tasks import process_payout_task
        process_payout_task.delay(str(payout.id))
        return Response({'status': 'Задача запущена'})