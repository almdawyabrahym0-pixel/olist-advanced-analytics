import duckdb

con = duckdb.connect(
    "/app/warehouse/olist.duckdb",
    read_only=True
)

tables = con.execute("""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'main'
      AND table_type = 'BASE TABLE'
    ORDER BY table_name
""").fetchall()

print(f"\nTOTAL TABLES: {len(tables)}")

for (table,) in tables:
    count = con.execute(
        f'SELECT COUNT(*) FROM main."{table}"'
    ).fetchone()[0]

    columns = con.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'main'
          AND table_name = ?
        ORDER BY ordinal_position
    """, [table]).fetchall()

    print(f"\nTABLE: {table} | ROWS: {count}")
    print("COLUMNS:", ", ".join(c[0] for c in columns))

con.close()
