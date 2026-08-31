"A module for converting GAMS SIPs to DataCite records for ingesting into Invenio RDM."

import json
import warnings
from collections.abc import Iterator
from pathlib import Path

from gamslib.sip.utils import is_bag, read_from_bag

from .models import DataCite


def create_datacite(bag_path: Path | str) -> dict:
    """Create a DataCite JSON file from a zipped bag file.

    Args:
        bag_path (Path): The path to the bag directory or zipped bag file.
    Returns:
        A JSON like dictionary representing the DataCite record.
    Raises:
        ValueError: If the bag_path does not exist or is not a valid bag.
    """
    bag_info_content = read_from_bag(bag_path, "data/meta/sip.json")
    sip_json = json.loads(bag_info_content.decode("utf-8"))
    datacite = DataCite.from_sip(sip_json)
    # TODO: endrich metadata from a config file, e.g. to add ORCIDs etc.
    # datacite.enrich_from_config()
    return datacite.as_dict()


def find_bags(bag_path: Path | str) -> Iterator[Path]:
    """Collect all SIPs to convert from a bag directory or zipped bag file.

    Args:
        bag_path (Path): The path to the bag directory or zipped bag file.
    Returns:
        An iterator of Path objects representing the paths to SIP bags (directories or zip files).
    Raises:
        ValueError: If the bag_path does not exist or is not a valid bag.
    """
    ignore_list = [".DS_Store", "Thumbs.db"]
    bag_path = Path(bag_path)
    if not bag_path.exists():
        raise ValueError(f"Bag path does not exist: {bag_path}")
    # the provided path is a single SIP bag, so we just return it if it is a valid SIP bag

    if is_bag(bag_path):
        yield bag_path
    else:  # we assume, the bag resided in a directory with multiple SIP bags, so we look for them
        for potential_sip in bag_path.glob("*"):
            if potential_sip.name in ignore_list:
                continue
            if is_bag(potential_sip):
                yield potential_sip
            else:
                warnings.warn(f"Not a SIP bag: {potential_sip}", UserWarning)


# TODO: Implement this function to prepare enrichment data for SIPs to DataCite conversion.
# def prepare_enrichment_data(root_path: Path) -> ItemCollector:
#     """Prepare data for enrichment of SIPs to DataCite conversion.

#     This function is a placeholder for future implementation. It currently does not
#     perform any actions.

#     Args:
#         root_path (Path): The path to the root directory containing SIP bags.
#     Returns:
#         ItemCollector: A collector containing the distinct persons and organizations
#         found in the SIPs.
#     """
#     collector = ItemCollector("SIP Enrichment Data Collector")
#     for sip_path in find_bags(root_paths):
#         datacite = DataCite.from_sip(json.loads(
#             read_from_bag(sip_path, "data/meta/sip.json").decode("utf-8"))
#             )
#         # collect all creators and contributors from the datacite metadata
#         items = list(datacite.metadata.creators)
#         # Add more if required
#         items.extend(datacite.metadata.get("contributors", []))
#         for item in items:
#             person_or_org = item.person_or_org
#             if person_or_org.identifiers:
#                 for identifier_type, identifier_value in person_or_org.identifiers:
#                     collector.person_or_org(
#                         item_type=person_or_org.entity_type,
#                         name=person_or_org.name,
#                         identifier_type=identifier_type,
#                         identifier_value=identifier_value
#                     )
#             else:
#                 collector.person_or_org(
#                     item_type=person_or_org.entity_type,
#                     name=person_or_org.name,
#                     identifier_type=None,
#                     identifier_value=None
#                 )
#         return collector


def convert_sips_to_datacite(
    root_path: Path | str, output_dir: Path | str
) -> list[Path]:
    """Create datacite.json files for all Bags under root_path.

    `root_path` can either be a sip bag (directory or zipped bag file) or
    a directory containing multiple sip bags. Currently the bags are only found,
    if they are direct children of the provided directory. The function
    does not search recursively, yet.

    Args:
        root_path (Path|str): The path to the root directory containing SIP bags.
        output_dir (Path|str): The path to the output directory.
    Returns:
        A list of Path objects pointing to the generated datacite files.
        The name of each file is the recid of the corresponding SIP bag, with a .json suffix.
    Raises:
        ValueError: If the root_path does not exist or is not a valid directory.
    """
    root_path = Path(root_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    datacite_files = []
    for sip_path in find_bags(root_path):
        datacite = DataCite.from_sip(
            json.loads(read_from_bag(sip_path, "data/meta/sip.json").decode("utf-8"))
        )
        output_file = output_dir / f"{datacite.gams_id.replace(':', '_')}.json"
        output_file.write_text(
            json.dumps(datacite.as_dict(), indent=2, ensure_ascii=False)
        )
        datacite_files.append(output_file)
    return datacite_files
