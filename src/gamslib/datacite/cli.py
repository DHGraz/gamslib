"""Command line interface for creating DataCite JSON files from SIP bags."""
import argparse

from .bag_to_datacite import convert_sips_to_datacite


def _make_cli_arg_parser():

    parser = argparse.ArgumentParser(
        description="Create a DataCite JSON file from a zipped bag file."
    )
    parser.add_argument(
        "bag_path",
        type=str,
        help="Path to the bag directory or zipped bag file.",
    )
    parser.add_argument(
        "-o",
        "--outputdir",
        type=str,
        default="datacite",
        help=(
            "Path to the output directory. This is the directory where the "
            "DataCite JSON file will be written. If not provided, a 'datacite' "
            "directory will be used as default value."
        ),
    )
    parser.add_argument(
        "-p",
        "--prepare",
        action="store_true",
        help=(
            "NOT IMPLEMENTED YET! "
            "If this flag is set, no datacite files will be created, "
            "but data will be extracted to be used for the real conversion."
            "This for example extracts a distinct list of creators and funders, "
            "which can be completed by eg. ORCID ids to be used for the real conversion."
        ),
    )
    return parser


def cli():
    """Command line interface for creating DataCite JSON files from SIP bags."""
    parser = _make_cli_arg_parser()
    args = parser.parse_args()

    if args.prepare:
        print("NOT IMPLEMENTED YET!")
        # prepare_enrichment_data(args.bag_path)
        # print(f"Prepared {len(sip_paths)} SIP bags for conversion. Check FIXME")
    else:
        creates_datacite_files = convert_sips_to_datacite(args.bag_path, args.outputdir)
        print(
            f"Created {len(creates_datacite_files)} DataCite JSON files in {args.outputdir}."
        )


if __name__ == "__main__":
    cli()
