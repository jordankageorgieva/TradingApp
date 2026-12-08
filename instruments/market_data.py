import json
from decimal import Decimal
from urllib.request import Request, urlopen
from urllib.parse import urlencode

from django.conf import settings

from instruments.cache import get_market_price, set_market_price


def fetch_market_price(symbol):
    url = 'https://api.twelvedata.com/exchange_rate'

    params = urlencode({
        'symbol': symbol,
    })

    request = Request(
        f'{url}?{params}',
        headers={
            'Authorization': f'apikey {settings.TWELVE_DATA_API_KEY}'
        }
    )

    with urlopen(request, timeout=10) as response:
        data = json.loads(response.read().decode('utf-8'))

    if 'rate' not in data:
        raise ValueError(data.get('message', 'Market data unavailable'))

    return Decimal(str(data['rate']))

def get_current_market_price(symbol):
    cached_price = get_market_price(symbol)

    if cached_price is not None:
        return cached_price

    price = fetch_market_price(symbol)

    set_market_price(symbol, price)

    return price