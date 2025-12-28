from django.db import models
from django.contrib.auth.models import User

class UserReport(models.Model):
    customer_id = models.CharField(max_length=100)
    reason = models.CharField(max_length=200)
    custom_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    transaction_id = models.CharField(max_length=20)
    customer_id = models.CharField(max_length=20)
    amount = models.FloatField()
    country = models.CharField(max_length=5)
    risk_score = models.IntegerField()
    fraud_flag = models.BooleanField()
    explanation = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.transaction_id
