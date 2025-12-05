import pytest
from unittest.mock import patch
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Payout
from .tasks import process_payout_task

class PayoutAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
    
    @patch('payouts.tasks.process_payout_task.delay')
    def test_create_payout_triggers_celery_task(self, mock_task):
        """Проверка вызова Celery задачи"""
        data = {
            'amount': '100.00',
            'currency': 'USD',
            'recipient_details': {'account_type': 'card', 'number': '4111111111111111'}
        }
        
        response = self.client.post('/api/payouts/', data, format='json')
        
        self.assertEqual(response.status_code, 201)
        self.assertTrue(mock_task.called)
        
        payout_id = response.data['id']
        mock_task.assert_called_once_with(payout_id)
    
    def test_invalid_amount_validation(self):
        """Валидация отрицательной суммы"""
        data = {
            'amount': '-10.00',
            'currency': 'USD',
            'recipient_details': {'account_type': 'card', 'number': '4111111111111111'}
        }
        
        response = self.client.post('/api/payouts/', data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('amount', response.data)

@pytest.mark.django_db
def test_celery_task_execution():
    """Интеграционный тест Celery задачи"""
    payout = Payout.objects.create(
        amount=100.00,
        currency='USD',
        recipient_details={'account_type': 'card', 'number': '4111111111111111'}
    )
    
    # Выполняем задачу синхронно для теста
    process_payout_task.apply(args=(str(payout.id),))
    
    payout.refresh_from_db()
    assert payout.status in [Payout.Status.COMPLETED, Payout.Status.FAILED]