from celery import shared_task
from django.db import transaction
from .models import Payout

@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={'max_retries': 3},
    default_retry_delay=60
)
def process_payout_task(payout_id: str):
    """Асинхронная обработка заявки"""
    try:
        with transaction.atomic():
            payout = Payout.objects.select_for_update().get(id=payout_id)
            
            if payout.status != Payout.Status.PENDING:
                return  # Уже обрабатывается
            
            payout.status = Payout.Status.PROCESSING
            payout.save(update_fields=['status'])
        
        # Имитация обработки
        time.sleep(5)  # Задержка для имитации работы
        
        # "Логика обработки"
        is_success = random.choice([True, True, False])  # 66% успеха
        
        with transaction.atomic():
            payout = Payout.objects.select_for_update().get(id=payout_id)
            if is_success:
                payout.status = Payout.Status.COMPLETED
            else:
                payout.status = Payout.Status.FAILED
                payout.error_message = 'Ошибка при обработке платежа'
            payout.save(update_fields=['status', 'error_message'])
            
    except Payout.DoesNotExist:
        logger.error(f"Payout {payout_id} not found")
    except Exception as e:
        logger.exception(f"Error processing payout {payout_id}")
        raise