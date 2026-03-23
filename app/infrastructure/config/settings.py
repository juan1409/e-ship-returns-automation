import logging

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
LOG_LEVEL = logging.INFO


def setup_logging():
    logging.basicConfig(format=LOG_FORMAT, level=LOG_LEVEL)
