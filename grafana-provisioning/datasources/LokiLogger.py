import time
import sys
import requests


LOKI_URL = "http://83.166.246.132:3100/loki/api/v1/push"

if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


class LokiLogger:
    def send_log_to_loki(self, message, job="app2", level="INFO"):
        """Отправляет лог в Loki"""
        timestamp = str(int(time.time() * 1_000_000_000))
        
        payload = {
            "streams": [{
                "stream": {
                    "job": job,
                    "level": level,
                    "service": "app2"
                },
                "values": [[timestamp, message]]
            }]
        }
        
        try:
            response = requests.post(LOKI_URL, json=payload)
            if response.status_code == 204:
                print(f"✓ [{level}] {message}")
            else:
                print(f"✗ Ошибка отправки: {response.status_code}")
        except Exception as e:
            print(f"✗ Ошибка: {e}")


def main():
    logger = LokiLogger()
    
    logger.send_log_to_loki("Тестовый2 INFO лог", "app2", "INFO")
    logger.send_log_to_loki("Тестовый2 WARN лог", "app2", "WARN")
    logger.send_log_to_loki("Тестовый2 ERROR лог", "app2", "ERROR")
    logger.send_log_to_loki("Тестовый2 лог с уровнем по умолчанию", "app2")
    logger.send_log_to_loki("Тестовый2 лог с job по умолчанию", level="INFO")
    logger.send_log_to_loki("Тестовый2 лог с обоими параметрами по умолчанию")


if __name__ == "__main__":
    main()
