#!/usr/bin/env python3
"""
Script to track EUR/JPY exchange rate daily and log to CSV
"""

import urllib.request
import json
from datetime import datetime
import os
import csv

CACHE_FILE = 'exchange_rate_cache.json'
DATA_FILE = 'exchange_rate_history.csv'
FALLBACK_RATE = 152.45


def get_eur_jpy_rate(use_cache=True):
    """Fetch current EUR/JPY exchange rate from an API"""
    try:
        # Try multiple APIs for redundancy
        apis = [
            'https://api.exchangerate-api.com/v4/latest/EUR',
            'https://open.er-api.com/v6/latest/EUR',
        ]

        rate = None
        for api_url in apis:
            try:
                response = urllib.request.urlopen(api_url, timeout=5)
                data = json.loads(response.read().decode())

                if 'rates' in data:
                    rate = data['rates'].get('JPY')

                if rate:
                    save_cache(rate)
                    log_rate(rate, 'API')
                    return rate
            except Exception:
                continue

        # If API fails, try cache
        if use_cache:
            cached_rate = load_cache()
            if cached_rate:
                log_rate(cached_rate, 'Cache')
                return cached_rate

        # Last resort: use fallback
        log_rate(FALLBACK_RATE, 'Fallback')
        return FALLBACK_RATE

    except Exception as e:
        print(f"Erreur: {e}")
        return None


def display_rate(rate, source='API'):
    """Display the exchange rate"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"\n{'='*50}")
    print(f"Taux de change EUR/JPY - {timestamp}")
    print(f"{'='*50}")
    print(f"1 EUR = {rate:.2f} JPY")
    print(f"Source: {source}")
    print(f"{'='*50}\n")


def log_rate(rate, source='API'):
    """Log rate to CSV file"""
    try:
        date = datetime.now().strftime('%Y-%m-%d')
        time = datetime.now().strftime('%H:%M:%S')

        file_exists = os.path.exists(DATA_FILE)

        with open(DATA_FILE, 'a', newline='') as f:
            writer = csv.writer(f)

            # Write header if file is new
            if not file_exists:
                writer.writerow(['Date', 'Time', 'EUR_to_JPY', 'Source'])

            writer.writerow([date, time, f'{rate:.2f}', source])

        display_rate(rate, source)
    except Exception as e:
        print(f"Erreur lors de l'enregistrement: {e}")


def save_cache(rate):
    """Save rate to cache file"""
    try:
        cache_data = {
            'rate': rate,
            'timestamp': datetime.now().isoformat()
        }
        with open(CACHE_FILE, 'w') as f:
            json.dump(cache_data, f)
    except Exception:
        pass


def load_cache():
    """Load rate from cache file"""
    try:
        if os.path.exists(CACHE_FILE):
            with open(CACHE_FILE, 'r') as f:
                data = json.load(f)
                return data.get('rate')
    except Exception:
        pass
    return None


if __name__ == "__main__":
    get_eur_jpy_rate()
