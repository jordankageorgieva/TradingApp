from django.core.cache import cache


def get_market_price(symbol):
    return cache.get(f'market_price_{symbol}')


def set_market_price(symbol, price):
    cache.set(f'market_price_{symbol}', price, timeout=30)