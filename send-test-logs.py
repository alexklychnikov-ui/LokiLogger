#!/usr/bin/env python3
"""
Эмулятор работы криптовалютного приложения
Отправляет логи в Loki с реалистичными событиями
"""
import requests
import time
import random
import string
from datetime import datetime, timezone
from typing import Dict, List

LOKI_URL = "http://83.166.246.132:3100/loki/api/v1/push"

# Имя приложения для лейблов в Loki (должно совпадать с тем, что использует дашборд Grafana)
APP_NAME = "app3"

# Сервисы приложения
SERVICES = {
    "api": {"weight": 40, "levels": {"info": 70, "warn": 20, "error": 10}},
    "trading": {"weight": 30, "levels": {"info": 60, "warn": 25, "error": 15}},
    "wallet": {"weight": 20, "levels": {"info": 75, "warn": 15, "error": 10}},
    "blockchain": {"weight": 10, "levels": {"info": 80, "warn": 15, "error": 5}},
}

# Криптовалюты
CRYPTO_SYMBOLS = ["BTC", "ETH", "USDT", "BNB", "SOL", "ADA", "XRP", "DOT", "DOGE", "MATIC"]
CRYPTO_NAMES = {
    "BTC": "Bitcoin",
    "ETH": "Ethereum",
    "USDT": "Tether",
    "BNB": "Binance Coin",
    "SOL": "Solana",
    "ADA": "Cardano",
    "XRP": "Ripple",
    "DOT": "Polkadot",
    "DOGE": "Dogecoin",
    "MATIC": "Polygon",
}


def generate_timestamp():
    """Генерирует наносекундный timestamp для Loki"""
    return str(int(time.time_ns()))


def generate_address(prefix="0x"):
    """Генерирует случайный криптоадрес"""
    return prefix + ''.join(random.choices(string.hexdigits.lower(), k=40))


def generate_tx_hash():
    """Генерирует хеш транзакции"""
    return '0x' + ''.join(random.choices(string.hexdigits.lower(), k=64))


def random_price(symbol):
    """Генерирует реалистичную цену для криптовалюты"""
    base_prices = {
        "BTC": 45000, "ETH": 2500, "USDT": 1.0, "BNB": 300,
        "SOL": 100, "ADA": 0.5, "XRP": 0.6, "DOT": 7,
        "DOGE": 0.08, "MATIC": 0.9
    }
    base = base_prices.get(symbol, 100)
    variation = random.uniform(-0.05, 0.05)  # ±5% волатильность
    return round(base * (1 + variation), 2)


def generate_api_log():
    """Генерирует логи API сервиса"""
    endpoints = [
        "/api/v1/ticker",
        "/api/v1/orderbook",
        "/api/v1/trades",
        "/api/v1/balance",
        "/api/v1/orders",
        "/api/v1/withdraw",
        "/api/v1/deposit",
        "/api/v1/user/profile",
    ]
    
    methods = ["GET", "POST", "PUT", "DELETE"]
    status_codes = {
        "info": [200, 201, 204],
        "warn": [400, 401, 403, 429],
        "error": [500, 502, 503, 504],
    }
    
    endpoint = random.choice(endpoints)
    method = random.choice(methods)
    level = random.choices(
        ["info", "warn", "error"],
        weights=[70, 20, 10]
    )[0]
    
    status = random.choice(status_codes[level])
    response_time = random.uniform(10, 500) if level == "info" else random.uniform(500, 5000)
    user_id = f"user_{random.randint(1000, 9999)}"
    
    if level == "info":
        message = f"API {method} {endpoint} | status={status} | response_time={response_time:.2f}ms | user_id={user_id}"
    elif level == "warn":
        reasons = ["Rate limit", "Invalid request", "Unauthorized", "Bad request"]
        message = f"API {method} {endpoint} | status={status} | reason={random.choice(reasons)} | user_id={user_id}"
    else:
        errors = ["Database timeout", "External API error", "Internal server error", "Service unavailable"]
        message = f"API {method} {endpoint} | status={status} | error={random.choice(errors)} | user_id={user_id}"
    
    return {
        "service": "api",
        "level": level,
        "message": message,
        "labels": {
            "app": APP_NAME,
            "service_name": APP_NAME,
            "service": "api",
            "level": level,
            "detected_level": level,
            "endpoint": endpoint.split("/")[-1],
        },
    }


def generate_trading_log():
    """Генерирует логи торгового сервиса"""
    actions = ["buy", "sell"]
    order_types = ["market", "limit", "stop-loss"]
    
    action = random.choice(actions)
    symbol = random.choice(CRYPTO_SYMBOLS)
    order_type = random.choice(order_types)
    price = random_price(symbol)
    amount = round(random.uniform(0.001, 10.0), 6)
    total = round(price * amount, 2)
    
    level_weights = [60, 25, 15]  # info, warn, error
    level = random.choices(["info", "warn", "error"], weights=level_weights)[0]
    
    order_id = f"ord_{random.randint(100000, 999999)}"
    user_id = f"user_{random.randint(1000, 9999)}"
    
    if level == "info":
        message = f"Order executed | {action.upper()} {amount} {symbol} @ {price} {CRYPTO_NAMES[symbol]} | total={total} USD | order_id={order_id} | user_id={user_id} | type={order_type}"
    elif level == "warn":
        warnings = ["Low liquidity", "Price slippage", "Partial fill", "Order pending"]
        message = f"Order {random.choice(warnings).lower()} | {action.upper()} {amount} {symbol} @ {price} | order_id={order_id} | user_id={user_id}"
    else:
        errors = ["Insufficient balance", "Market closed", "Order rejected", "Price too high"]
        message = f"Order failed | {action.upper()} {amount} {symbol} | error={random.choice(errors)} | order_id={order_id} | user_id={user_id}"
    
    return {
        "service": "trading",
        "level": level,
        "message": message,
        "labels": {
            "app": APP_NAME,
            "service_name": APP_NAME,
            "service": "trading",
            "level": level,
            "detected_level": level,
            "symbol": symbol,
            "action": action,
        },
    }


def generate_wallet_log():
    """Генерирует логи кошелька"""
    operations = ["deposit", "withdraw", "transfer", "balance_check"]
    operation = random.choice(operations)
    
    symbol = random.choice(CRYPTO_SYMBOLS)
    amount = round(random.uniform(0.01, 100.0), 6)
    address = generate_address()
    tx_hash = generate_tx_hash()
    
    level_weights = [75, 15, 10]  # info, warn, error
    level = random.choices(["info", "warn", "error"], weights=level_weights)[0]
    
    user_id = f"user_{random.randint(1000, 9999)}"
    
    if level == "info":
        if operation == "deposit":
            message = f"Deposit received | {amount} {symbol} | from={address} | tx_hash={tx_hash} | user_id={user_id} | confirmed"
        elif operation == "withdraw":
            message = f"Withdrawal initiated | {amount} {symbol} | to={address} | tx_hash={tx_hash} | user_id={user_id} | pending"
        elif operation == "transfer":
            to_address = generate_address()
            message = f"Transfer completed | {amount} {symbol} | from={address} | to={to_address} | tx_hash={tx_hash} | user_id={user_id}"
        else:
            balance = round(random.uniform(0.1, 1000.0), 6)
            message = f"Balance checked | {symbol} balance={balance} | user_id={user_id}"
    elif level == "warn":
        warnings = ["Low balance", "Pending confirmation", "Network congestion", "High fee"]
        message = f"Wallet {operation} | {amount} {symbol} | warning={random.choice(warnings)} | user_id={user_id}"
    else:
        errors = ["Invalid address", "Insufficient funds", "Network error", "Transaction failed"]
        message = f"Wallet {operation} failed | {amount} {symbol} | error={random.choice(errors)} | user_id={user_id}"
    
    return {
        "service": "wallet",
        "level": level,
        "message": message,
        "labels": {
            "app": APP_NAME,
            "service_name": APP_NAME,
            "service": "wallet",
            "level": level,
            "detected_level": level,
            "operation": operation,
            "symbol": symbol,
        },
    }


def generate_blockchain_log():
    """Генерирует логи блокчейн сервиса"""
    events = ["block_mined", "transaction_confirmed", "node_sync", "chain_reorg"]
    event = random.choice(events)
    
    symbol = random.choice(["BTC", "ETH", "BNB"])
    block_height = random.randint(800000, 900000)
    tx_hash = generate_tx_hash()
    
    level_weights = [80, 15, 5]  # info, warn, error
    level = random.choices(["info", "warn", "error"], weights=level_weights)[0]
    
    if level == "info":
        if event == "block_mined":
            message = f"Block mined | height={block_height} | hash={tx_hash[:16]}... | network={symbol} | transactions={random.randint(100, 2000)}"
        elif event == "transaction_confirmed":
            confirmations = random.randint(1, 12)
            message = f"Transaction confirmed | tx_hash={tx_hash} | confirmations={confirmations} | network={symbol}"
        elif event == "node_sync":
            sync_percent = random.randint(95, 100)
            message = f"Node sync | network={symbol} | progress={sync_percent}% | blocks_behind={random.randint(0, 10)}"
        else:
            message = f"Chain reorganization | network={symbol} | depth={random.randint(1, 6)} | blocks={random.randint(1, 3)}"
    elif level == "warn":
        warnings = ["Slow sync", "High latency", "Low peers", "Fork detected"]
        message = f"Blockchain {event} | network={symbol} | warning={random.choice(warnings)}"
    else:
        errors = ["Node disconnected", "Sync failed", "Invalid block", "Network error"]
        message = f"Blockchain {event} failed | network={symbol} | error={random.choice(errors)}"
    
    return {
        "service": "blockchain",
        "level": level,
        "message": message,
        "labels": {
            "app": APP_NAME,
            "service_name": APP_NAME,
            "service": "blockchain",
            "level": level,
            "detected_level": level,
            "network": symbol,
            "event": event,
        },
    }


def generate_log_entry():
    """Генерирует случайную запись лога"""
    # Выбираем сервис с учетом весов
    services_list = []
    weights_list = []
    for service, config in SERVICES.items():
        services_list.append(service)
        weights_list.append(config["weight"])
    
    service = random.choices(services_list, weights=weights_list)[0]
    
    # Генерируем лог в зависимости от сервиса
    if service == "api":
        return generate_api_log()
    elif service == "trading":
        return generate_trading_log()
    elif service == "wallet":
        return generate_wallet_log()
    elif service == "blockchain":
        return generate_blockchain_log()


def send_logs_to_loki(streams):
    """Отправляет логи в Loki"""
    if not streams:
        return False
    
    payload = {"streams": streams}
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = requests.post(LOKI_URL, json=payload, timeout=30)
            response.raise_for_status()
            return True
        except requests.exceptions.Timeout:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                print(f"⏳ Таймаут, повтор через {wait_time}с (попытка {attempt + 1}/{max_retries})...")
                time.sleep(wait_time)
            else:
                print(f"❌ Таймаут после {max_retries} попыток")
                return False
        except requests.exceptions.RequestException as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                print(f"⚠️  Ошибка: {e}, повтор через {wait_time}с (попытка {attempt + 1}/{max_retries})...")
                time.sleep(wait_time)
            else:
                print(f"❌ Ошибка при отправке логов после {max_retries} попыток: {e}")
                return False
    
    return False


def main():
    """Основной цикл эмуляции"""
    print("🚀 Запуск эмулятора криптовалютного приложения")
    print("📊 Сервисы: API, Trading, Wallet, Blockchain")
    print("⏸️  Для остановки нажмите Ctrl+C\n")
    
    buffer = {}  # Буфер для группировки логов по потокам
    last_send = time.time()
    send_interval = 2.0  # Отправляем каждые 2 секунды
    log_count = 0
    
    try:
        while True:
            # Генерируем лог
            log_entry = generate_log_entry()
            timestamp = generate_timestamp()
            
            # Формируем ключ потока
            labels = log_entry["labels"]
            stream_key = tuple(sorted(labels.items()))
            
            # Добавляем в буфер
            if stream_key not in buffer:
                buffer[stream_key] = {
                    "stream": labels,
                    "values": []
                }
            
            buffer[stream_key]["values"].append([
                timestamp,
                log_entry["message"]
            ])
            
            log_count += 1
            
            # Отправляем если прошло достаточно времени или буфер большой
            current_time = time.time()
            if current_time - last_send >= send_interval or len(buffer) >= 10:
                streams = list(buffer.values())
                if send_logs_to_loki(streams):
                    print(f"✓ Отправлено {len(streams)} потоков, {log_count} логов | {datetime.now().strftime('%H:%M:%S')}")
                buffer.clear()
                last_send = current_time
            
            # Задержка между генерацией логов (0.1-1.5 секунды)
            delay = random.uniform(0.1, 1.5)
            time.sleep(delay)
            
    except KeyboardInterrupt:
        # Отправляем оставшиеся логи перед выходом
        if buffer:
            streams = list(buffer.values())
            send_logs_to_loki(streams)
            print(f"\n✓ Отправлены оставшиеся логи ({len(streams)} потоков)")
        print(f"\n🛑 Остановлено. Всего отправлено логов: {log_count}")


if __name__ == "__main__":
    main()
