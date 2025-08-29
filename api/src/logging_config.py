import logging
import sys


def set_stdout_stream_handler(log: logging.Logger):
    stream_handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    stream_handler.setFormatter(formatter)

    log.addHandler(stream_handler)
