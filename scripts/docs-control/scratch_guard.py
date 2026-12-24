"""RL-67: the scratch guard of the docs-control database tools.

A tool of this folder that writes to a database writes only into a target that shows BOTH the name pattern below and the
scratch marker row: the database comment bc-scratch-database, set by whoever made the database. guard_sql() is put inside the
writing transaction, before its first write, so the server refuses the run and nothing is written.
"""
SCRATCH_MARKER = "bc-scratch-database"
SCRATCH_NAME_PATTERN = r"^rb_[a-z0-9_]{1,40}$"


def guard_sql() -> str:
    return "\n".join((
        "DO $rl67$",
        "BEGIN",
        f"  IF current_database() !~ '{SCRATCH_NAME_PATTERN}' OR (SELECT shobj_description(oid, 'pg_database')",
        f"      FROM pg_database WHERE datname = current_database()) IS DISTINCT FROM '{SCRATCH_MARKER}' THEN",
        "    RAISE EXCEPTION 'REFUSED: % is not a declared scratch database (name rb_..., comment "
        f"{SCRATCH_MARKER})', current_database();",
        "  END IF;",
        "END",
        "$rl67$;",
    ))


def mark_sql(database: str) -> str:
    return f"COMMENT ON DATABASE {database} IS '{SCRATCH_MARKER}';"
