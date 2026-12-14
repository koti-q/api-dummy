import argparse
import logging

from http.server import ThreadingHTTPServer

from config import load_config
from database import Database
from handlers import OrderRequestHandler
from init_db import initialize_database


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--config",
        default="config.json"
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s"
    )
    config = load_config(args.config)

    host = config["server"]["host"]
    port = config["server"]["port"]

    database_path = config["database"]["path"]
    initialize_database(database_path)

    server = ThreadingHTTPServer(
        (host, port),
        OrderRequestHandler
    )
    server.database = Database(database_path)
    server.daemon_threads = True

    logging.info(
        "API started: http://%s:%s",
        host,
        port
    )

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        logging.info("Stopping server...")

    finally:
        server.server_close()


if __name__ == "__main__":
    main()