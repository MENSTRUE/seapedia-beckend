from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Wallet, WalletTransaction, TransactionType
from .serializers import WalletSerializer
from users.permissions import IsBuyer

class WalletView(APIView):
    permission_classes = [IsBuyer]

    def get(self, request):
        wallet, _ = Wallet.objects.get_or_create(buyer=request.user)
        return Response(WalletSerializer(wallet).data)

class TopUpView(APIView):
    permission_classes = [IsBuyer]

    def post(self, request):
        amount = request.data.get('amount')
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except (TypeError, ValueError):
            return Response({'error': 'Invalid amount'}, status=400)

        wallet, _ = Wallet.objects.get_or_create(buyer=request.user)
        wallet.balance += amount
        wallet.save()
        WalletTransaction.objects.create(
            wallet=wallet,
            amount=amount,
            transaction_type=TransactionType.TOPUP,
            description=f'Top up Rp{amount:,.0f}'
        )
        return Response({'message': 'Top up successful', 'balance': wallet.balance})
