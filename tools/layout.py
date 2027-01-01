"""Where scripts go. This is the one place that lists the platform and topic folders.

The checker, the catalog listing, the issue form and the folder README files all read from
here or are tested against it, so adding or renaming a folder starts with this file. The
website builds its links and tags from these folder names, so read docs/catalog-and-site.md
before changing one that already holds scripts.
"""

from __future__ import annotations

import re

# Folder name, the title the website shows, and what belongs in the folder.
TOPICS = {
    "always-on": ("Always On", "Availability groups, listeners, replica health, failover and readiness checks."),
    "backup": ("Backup & Recovery", "Backup history, restore checks and anything about recoverability."),
    "cdc": ("Change Data Capture", "Setting up and checking change data capture, its capture jobs, latency and cleanup."),
    "health-checks": (
        "Health checks",
        "Read-only checks that say whether an instance or a database is in good shape, such as capacity, jobs, configuration and errors.",
    ),
    "maintenance": ("Maintenance", "Index and statistics work, vacuuming, integrity checks, cleanup and housekeeping jobs."),
    "performance": ("Performance", "Waits, slow queries, missing and unused indexes, and plans."),
    "replication": ("Replication", "Setting up and checking replication, and finding out why it is behind."),
    "security": ("Security", "Logins, roles, permissions, auditing and encryption checks."),
    "troubleshooting": (
        "Troubleshooting",
        "Scripts to run when something is already wrong, such as blocking, long running sessions, failed jobs and errors.",
    ),
}

# Platform folder, the name people know it by, and the topic folders it has.
PLATFORMS = {
    "sql-server": {
        "name": "SQL Server",
        "topics": ["always-on", "backup", "cdc", "health-checks", "maintenance", "performance", "replication", "security", "troubleshooting"],
    },
    "postgres": {
        "name": "PostgreSQL",
        "topics": ["backup", "health-checks", "maintenance", "performance", "replication", "security", "troubleshooting"],
    },
}

# Folders that were renamed or merged, so that an old branch or an old guide gets a useful message.
RETIRED_TOPICS = {"monitoring": "health-checks"}

# Folder names people use for a language. The language is in the header and the extension instead.
LANGUAGE_FOLDERS = {"powershell", "tsql", "sql", "pgsql", "plpgsql", "bash", "python", "shell"}

# Other spellings people use for a platform folder, with the separators and capitals removed.
PLATFORM_SPELLINGS = {
    "sqlserver": "sql-server",
    "mssql": "sql-server",
    "postgres": "postgres",
    "postgresql": "postgres",
    "pgsql": "postgres",
}


def squash(name: str) -> str:
    """Lowercase a folder name and drop hyphens, underscores and spaces, to spot near misses."""
    return re.sub(r"[-_ ]", "", name.lower())


def topic_title(topic: str) -> str:
    return TOPICS[topic][0] if topic in TOPICS else topic.replace("-", " ").title()


def suggest_platform(name: str):
    return PLATFORM_SPELLINGS.get(squash(name))


def suggest_topic(platform: str, name: str):
    for topic in PLATFORMS[platform]["topics"]:
        if squash(topic) == squash(name):
            return topic
    return None
