# # custom_components/utils.py
# from typing import Text
# import os
#
#
# def get_resource_path(resource_type: Text, filename: Text) -> Text:
#     """Get absolute path for resource files."""
#     project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#     return os.path.join(project_root, "data", "resources", resource_type, filename)
#
#
# def load_json_resource(resource_type: Text, filename: Text) -> dict:
#     """Load JSON resource file."""
#     import json
#
#     path = get_resource_path(resource_type, filename)
#     with open(path, "r", encoding="utf-8") as f:
#         return json.load(f)
#
#
# def load_text_resource(resource_type: Text, filename: Text) -> set:
#     """Load text resource file."""
#     path = get_resource_path(resource_type, filename)
#     with open(path, "r", encoding="utf-8") as f:
#         return set(line.strip() for line in f)
