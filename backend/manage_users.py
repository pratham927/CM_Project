"""Create or update ASHA and supervisor accounts, for a hosted deployment with SEED_DEMO_USERS=false.

Usage, from backend/ (on the host's shell):
    python manage_users.py add USERNAME "Full name" asha --district Mysuru --block Hunsur
    python manage_users.py add USERNAME "Full name" supervisor
    python manage_users.py list

The password is asked for interactively (or read from the MANAGE_USERS_PASSWORD environment variable), so it
never appears in shell history. Re-adding an existing username resets that account's password and details.
"""

import argparse
import getpass
import os
import sys

from sqlalchemy import select

import auth
import db


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("add")
    add.add_argument("username")
    add.add_argument("name")
    add.add_argument("role", choices=["asha", "supervisor"])
    add.add_argument("--district", default="")
    add.add_argument("--block", default="")
    sub.add_parser("list")
    args = ap.parse_args(argv)
    if args.cmd == "list":
        with db.session_factory()() as s:
            for u in s.scalars(select(db.UserRow).order_by(db.UserRow.username)):
                print(f"{u.username}\t{u.role}\t{u.name}\t{u.district}/{u.block}")
        return 0
    password = os.environ.get("MANAGE_USERS_PASSWORD") or getpass.getpass("Password: ")
    if len(password) < 10:
        print("password must be at least 10 characters", file=sys.stderr)
        return 2
    user = auth.create_user(args.username, args.name, args.role, password, args.district, args.block)
    print(f"saved {user.username} ({user.role})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
