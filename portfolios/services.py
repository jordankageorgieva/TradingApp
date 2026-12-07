from decimal import Decimal

from django.db.models import Sum


def get_portfolio_summary(portfolio):

    zero = Decimal('0.00')

    # Deposits
    deposits = portfolio.transactions.filter(
        transaction_type='DEPOSIT'
    ).aggregate(total=Sum('amount'))['total'] or zero

    # Withdrawals
    withdrawals = portfolio.transactions.filter(
        transaction_type='WITHDRAWAL'
    ).aggregate(total=Sum('amount'))['total'] or zero

    # Realized profit/loss
    realized_pnl = portfolio.trades.filter(
        status='CLOSED'
    ).aggregate(total=Sum('profit_loss'))['total'] or zero

    # Unrealized profit/loss
    unrealized_pnl = portfolio.positions.aggregate(
        total=Sum('unrealized_pnl')
    )['total'] or zero

    # Balance
    balance = (
        portfolio.initial_balance
        + deposits
        - withdrawals
        + realized_pnl
    )

    # Equity
    equity = balance + unrealized_pnl

    return {
        'initial_balance': portfolio.initial_balance,
        'deposits': deposits,
        'withdrawals': withdrawals,
        'realized_pnl': realized_pnl,
        'unrealized_pnl': unrealized_pnl,
        'balance': balance,
        'equity': equity,
    }

def get_portfolio_performance(portfolio):
    summary = get_portfolio_summary(portfolio)

    initial_balance = summary['initial_balance']
    equity = summary['equity']

    if initial_balance:
        total_return = (
            (equity - initial_balance) / initial_balance
        ) * Decimal('100')
    else:
        total_return = Decimal('0.00')

    return {
        **summary,
        'total_return_percent': total_return,
    }