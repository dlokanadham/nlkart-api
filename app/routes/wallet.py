from datetime import datetime, timezone
from flask import request, g
from flask_restx import Namespace, Resource, fields
from sqlalchemy import text
from app.database import get_db
from app.models.user import User
from app.middleware.auth import role_required

api = Namespace('wallet', description='Wallet operations')

recharge_model = api.model('Recharge', {
    'amount': fields.Float(required=True, description='Amount to recharge (min 100, max 50000)')
})


@api.route('')
class Wallet(Resource):
    @api.doc(security='basicAuth')
    @role_required('EndUser')
    def get(self):
        """Get wallet balance and recent transactions"""
        db = get_db()
        try:
            user = db.query(User).filter(User.UserId == g.current_user.UserId).first()
            balance = float(user.WalletBalance) if user.WalletBalance else 0

            # Get recent transactions
            result = db.execute(
                text("""
                    SELECT t.TransactionId, t.Amount, t.Type, t.BalanceAfter, t.CreatedAt, t.OrderId
                    FROM Transactions t
                    WHERE t.UserId = :user_id
                    ORDER BY t.CreatedAt DESC
                """),
                {'user_id': g.current_user.UserId}
            )
            transactions = []
            for row in result:
                transactions.append({
                    'transactionId': row[0],
                    'amount': float(row[1]),
                    'type': row[2],
                    'balanceAfter': float(row[3]),
                    'createdAt': row[4].isoformat() if row[4] else None,
                    'orderId': row[5]
                })

            return {
                'success': True,
                'data': {
                    'balance': round(balance, 2),
                    'transactions': transactions
                }
            }, 200
        finally:
            db.close()


@api.route('/recharge')
class WalletRecharge(Resource):
    @api.doc(security='basicAuth')
    @api.expect(recharge_model)
    @role_required('EndUser')
    def post(self):
        """Recharge wallet balance"""
        data = request.get_json()
        if not data:
            return {'success': False, 'message': 'Request body is required'}, 400

        amount = data.get('amount')
        if not amount or amount < 100:
            return {'success': False, 'message': 'Minimum recharge amount is Rs.100'}, 400
        if amount > 50000:
            return {'success': False, 'message': 'Maximum recharge amount is Rs.50,000'}, 400

        db = get_db()
        try:
            user = db.query(User).filter(User.UserId == g.current_user.UserId).first()
            old_balance = float(user.WalletBalance) if user.WalletBalance else 0
            new_balance = old_balance + amount

            user.WalletBalance = round(new_balance, 2)

            now = datetime.now(timezone.utc)
            db.execute(
                text("""
                    INSERT INTO Transactions (UserId, OrderId, Amount, Type, BalanceAfter, CreatedAt)
                    VALUES (:user_id, NULL, :amount, 'Credit', :balance_after, :created_at)
                """),
                {
                    'user_id': g.current_user.UserId,
                    'amount': round(amount, 2),
                    'balance_after': round(new_balance, 2),
                    'created_at': now
                }
            )

            db.commit()

            return {
                'success': True,
                'message': f'Rs.{amount:.2f} added to wallet successfully',
                'data': {
                    'newBalance': round(new_balance, 2),
                    'amountAdded': round(amount, 2)
                }
            }, 200
        except Exception as e:
            db.rollback()
            return {'success': False, 'message': str(e)}, 500
        finally:
            db.close()
