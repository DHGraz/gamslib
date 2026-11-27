"""Command line interface for creating DataCite JSON files from SIP bags."""

import argparse
from pathlib import Path

from gamslib.aip.sip_to_invenio import sip_to_invenio_aip


def _make_cli_arg_parser():

    parser = argparse.ArgumentParser(
        description=(
            "Create an AIP from a SIP. "
            "Normally you should not use this command line interface, but "
            "the Python API instead or a tool, which uses the Python API. "
            "This CLI is only for testing and debugging purposes."
        )
    )
    parser.add_argument(
        "sip_path",
        type=str,
        help="Path to the SIP directory.",
    )
    parser.add_argument(
        "aip_path",
        type=str,
        help="Path to the AIP directory.",
    )
    parser.add_argument(
        "--aip-format",
        type=str,
        choices=["dir", "zip"],
        default="dir",
        help="Format of the AIP to create. Options are 'dir' (directory) or 'zip' (ZIP file).",
    )
    parser.add_argument(
        "--pid",
        type=str,
        default="0000/0000.test_pid",
        help="The PID of the AIP.",
    )
    parser.add_argument(
        "--version",
        type=str,
        default="1.0",
        help="The version of the AIP.",
    )
    parser.add_argument(
        "--fast",
        action="store_true",
        help="Use fast validation (no format validation, uses the format info from the SIP).",
    )
    return parser


def cli():
    """Command line interface for creating DataCite JSON files from SIP bags."""
    parser = _make_cli_arg_parser()
    args = parser.parse_args()

    sip_path = Path(args.sip_path)
    aip_path = Path(args.aip_path)
    aip_path.parent.mkdir(parents=True, exist_ok=True)
    sip_to_invenio_aip(
        args.pid,
        args.version,
        sip_path,
        aip_path,
        aip_format=args.aip_format,
        fast_mode=args.fast,
    )


if __name__ == "__main__":
    cli()
