from decimal import Decimal
from typing import Dict, Any
from .models import Payout

class PayoutService:
    @staticmethod
    def create_payout(data: Dict[str, Any]) -> Payout:
        """Создание заявки с валидацией и запуском задачи"""
        # Валидация суммы
        if data['amount'] <= Decimal('0'):
            raise ValidationError({'amount': 'Сумма должна быть положительной'})
        
        # Валидация реквизитов
        if data['recipient_details']['account_type'] not in ['card', 'bank_account']:
            raise ValidationError({'recipient_details': 'Неверный тип счета'})
        
        # Создание объекта
        payout = Payout.objects.create(**data)
        
        # Запуск асинхронной обработки
        from .tasks import process_payout_task
        process_payout_task.delay(str(payout.id))
        
        return payout
    
    @staticmethod
    def validate_status_transition(current: str, new: str) -> bool:
        """Валидация переходов статусов"""
        allowed_transitions = {
            'pending': ['processing', 'cancelled'],
            'processing': ['completed', 'failed'],
            'completed': [],
            'failed': ['pending'],
            'cancelled': []
        }
        return new in allowed_transitions.get(current, [])