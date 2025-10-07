def get_performance_data(start_time, end_time):
    """Fetch performance metrics between two timestamps using psycopg (v3)."""
    import os
    import psycopg

    # Build connection string from env (fallbacks) rather than relying on config.DATABASE_URL which isn't defined
    db_host = os.getenv('DB_HOST', 'localhost')
    db_port = os.getenv('DB_PORT', '5432')
    db_name = os.getenv('DB_NAME', 'postgres')
    db_user = os.getenv('DB_USER', 'postgres')
    db_password = os.getenv('DB_PASSWORD', 'password')

    conn_str = f"host={db_host} port={db_port} dbname={db_name} user={db_user} password={db_password}"

    performance_data = []

    try:
        with psycopg.connect(conn_str) as conn:
            with conn.cursor() as cur:
                query = (
                    "SELECT * FROM performance_metrics "
                    "WHERE timestamp BETWEEN %s AND %s "
                    "ORDER BY timestamp ASC"
                )
                cur.execute(query, (start_time, end_time))
                performance_data = cur.fetchall()
    except Exception as e:
        print(f"An error occurred querying performance_metrics: {e}")

    return performance_data