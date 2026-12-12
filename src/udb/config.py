import yaml

from .common import Failure, overlap, require, safe, validate


class StrictLoader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        event = self.peek_event()
        require(
            not event.anchor and not getattr(event, "tag", None),
            "CONFIG_INVALID",
            "Remove YAML tags and anchors",
            "",
            2,
        )
        node = super().compose_node(parent, index)
        if node.id == "scalar":
            allowed = {"str", "int", "bool"}
            kind = node.tag.split(":")[-1]
            require(
                kind in allowed
                and (kind != "bool" or node.value in ("true", "false"))
                and (kind != "int" or node.value.isdecimal() and str(int(node.value)) == node.value),
                "CONFIG_INVALID",
                "Use plain decimal integers and true/false",
                "",
                2,
            )
        return node

    def construct_mapping(self, node, deep=False):
        keys = [key.value for key, _ in node.value if key.tag == "tag:yaml.org,2002:str"]
        require(len(set(keys)) == len(node.value), "CONFIG_INVALID", "Use unique string keys", "", 2)
        return super().construct_mapping(node, deep)


def load(raw, name=".udb.yml"):
    require(len(raw) <= 65536, "RESOURCE_LIMIT", "Reduce config to 64 KiB", name, 7)
    try:
        cfg = yaml.load(raw.decode(), Loader=StrictLoader)
    except (yaml.YAMLError, ValueError, RecursionError):
        raise Failure("CONFIG_INVALID", "Review YAML syntax and depth", name, 2)
    validate("config", cfg)
    roots = []
    resources = set()
    for source in cfg["sources"]:
        roots.append(safe(source["root"]))
        for glob in source.setdefault("include", ["**/*.md", "**/*.markdown"]) + source.setdefault(
            "exclude", []
        ):
            safe(glob, pattern=True)
        resources.update(safe(p) for p in source.setdefault("resources", []))
    for target, options in cfg["outputs"].items():
        enabled = options.setdefault("enabled", target == "gfm")
        options.setdefault("storage", "commit" if target == "gfm" else "artifact")
        require(
            not enabled or target == "gfm" or options["storage"] == "artifact",
            "CONFIG_INVALID", "Optional publishing is artifact-only pending validation", name, 2
        )
        require(
            "destination" in options,
            "CONFIG_INVALID",
            "Declare destination for each listed target",
            name,
            2,
        )
        dest = safe(options["destination"])
        require(
            not any(overlap(dest, r) for r in resources | {name}),
            "PATH_UNSAFE",
            "Separate outputs from resources and configuration",
        )
        roots.append(dest)
    for i, root in enumerate(roots):
        require(
            not any(overlap(root, other) for other in roots[:i]),
            "PATH_UNSAFE",
            "Separate source and destination roots",
        )
    for key, default in dict(
        on_loss="fail_material",
        deletion="retain",
        manual_edits="block",
        missing_links="fail",
        remote_resources="deny_fetch",
        artifact_retention_days=7,
    ).items():
        cfg["policies"].setdefault(key, default)
    return cfg
