bind = "0.0.0.0:8000"

workers = 4

threads = 2

timeout = 120

accesslog = "logs/gunicorn_access.log"

errorlog = "logs/gunicorn_error.log"

capture_output = True
