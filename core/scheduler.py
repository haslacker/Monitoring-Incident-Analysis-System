import time

def run_loop(task, interval):
    while True:
        task()
        time.sleep(interval)