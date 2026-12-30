"""Export only the game's Su-57 stores. The motion is for visual inspection."""
from copy import deepcopy
import json
from pathlib import Path
import struct

BASE = Path(__file__).resolve().parents[2]
SOURCE = BASE / "output/SKYTRACE_Su57.glb"
DEST = BASE / "output/Su57_Stores"
STORES = [
    ("R-74M2", "DartR", "13"),
    ("R-77M", "FoxL", "07"),
    ("KAB-500S", "HammerR", "14"),
    ("Kh-69", "CruiseR", "10"),
]


def read_file(path):
    raw = path.read_bytes()
    magic, v, length, meta_size, tag = struct.unpack_from("<4s3I4s", raw)
    if (magic, v, length, tag) != (b"glTF", 2, len(raw), b"JSON"):
        raise ValueError(f"Unsupported source {path}")
    doc = json.loads(raw[20:20 + meta_size])
    return doc, memoryview(raw)[28 + meta_size:]


class Store:
    """Retain the original mesh data, UVs, material maps and local pivots."""

    def __init__(self, doc, raw, label):
        self.src = doc
        self.raw = raw
        self.label = label
        self.target = {
            "asset": {"version": "2.0", "generator": "SKYTRACE 1.4 / Su-57"},
            "scene": 0, "scenes": [{"name": label, "nodes": [0]}],
            "nodes": [{"name": label + " mount"}],
            "animations": [],
        }
        self.buf = bytearray()
        self.idx = {}

    def add(self, category, item):
        items = self.target.setdefault(category, [])
        items.append(item)
        return len(items) - 1

    def view(self, data, item=None):
        item = {} if item is None else item
        self.buf.extend(b"\0" * (-len(self.buf) % 4))
        item.update(buffer=0, byteOffset=len(self.buf), byteLength=len(data))
        self.buf.extend(data)
        return self.add("bufferViews", item)

    def transfer(self, category, i):
        """Remap a resource and its dependencies to compact file-local indices."""
        key = (category, i)
        if key in self.idx:
            return self.idx[key]
        item = deepcopy(self.src[category][i])
        if category == "bufferViews":
            start = item.get("byteOffset", 0)
            stop = start + item["byteLength"]
            self.idx[key] = self.view(self.raw[start:stop], item)
            return self.idx[key]
        result = self.add(category, item)
        self.idx[key] = result
        if category in ("accessors", "images"):
            item["bufferView"] = self.transfer("bufferViews", item["bufferView"])
        elif category == "textures":
            item["source"] = self.transfer("images", item["source"])
            if "sampler" in item:
                item["sampler"] = self.transfer("samplers", item["sampler"])
        elif category == "materials":
            self.textures(item)
        elif category == "meshes":
            for prim in item["primitives"]:
                for k, v in prim["attributes"].items():
                    prim["attributes"][k] = self.transfer("accessors", v)
                prim["indices"] = self.transfer("accessors", prim["indices"])
                prim["material"] = self.transfer("materials", prim["material"])
        elif category == "nodes":
            if "mesh" in item:
                item["mesh"] = self.transfer("meshes", item["mesh"])
            if "children" in item:
                item["children"] = [self.transfer("nodes", n) for n in item["children"]]
        return result

    def textures(self, obj):
        for key, child in obj.items():
            if isinstance(child, dict):
                if key.endswith("Texture") and "index" in child:
                    child["index"] = self.transfer("textures", child["index"])
                else:
                    self.textures(child)

    def vectors(self, a, n):
        acc = self.src["accessors"][a]
        view = self.src["bufferViews"][acc["bufferView"]]
        off = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = view.get("byteStride", n * 4)
        return [struct.unpack_from(f"<{n}f", self.raw, off + j * stride)
                for j in range(acc["count"])]

    def output(self, rows):
        n = len(rows[0])
        data = b"".join(struct.pack(f"<{n}f", *v) for v in rows)
        return self.add("accessors", {
            "bufferView": self.view(data), "componentType": 5126,
            "type": f"VEC{n}", "count": len(rows)
        })

    @staticmethod
    def channel(clip, nid, path, times, values):
        clip["channels"].append({
            "sampler": len(clip["samplers"]), "target": {"node": nid, "path": path}
        })
        clip["samplers"].append({"input": times, "output": values, "interpolation": "LINEAR"})

    def assemble(self, joint, number):
        source_id = next(i for i, n in enumerate(self.src["nodes"]) if n["name"] == joint)
        pivot = self.transfer("nodes", source_id)
        self.target["nodes"][0]["children"] = [pivot]
        for attr in ("translation", "scale", "rotation"):
            self.target["nodes"][pivot].pop(attr, None)
        source = next(a for a in self.src["animations"] if a["name"].startswith(number + " "))
        clips = [{"name": f"0{i+1} {name}", "channels": [], "samplers": []}
                 for i, name in enumerate(["Release", "Open wings", "Fold wings"])]
        for ch in source["channels"]:
            t = ch["target"]
            k = ("nodes", t["node"])
            path = t["path"]
            if k not in self.idx or path == "scale":
                continue
            local = self.idx[k]
            sampler = source["samplers"][ch["sampler"]]
            times = self.transfer("accessors", sampler["input"])
            rows = self.vectors(sampler["output"], 3 if path == "translation" else 4)
            if path == "translation" and local == pivot:
                home = rows[0]
                rows = [tuple(v - b for v, b in zip(row, home)) for row in rows]
            values = self.output(rows)
            self.channel(clips[0], local, path, times, values)
            if local != pivot and path == "rotation":
                self.channel(clips[1], local, path, times, values)
                self.channel(clips[2], local, path, times, self.output(rows[::-1]))
        if not clips[0]["channels"]:
            raise ValueError(f"No animation for {joint}")
        # A wing-only clip can be played immediately after the release without
        # leaving the display model outside the camera's field of view.
        if clips[1]["channels"]:
            clock = clips[1]["samplers"][0]["input"]
            count = self.target["accessors"][clock]["count"]
            origin = self.output([(0., 0., 0.)] * count)
            for c in clips[1:]:
                self.channel(c, pivot, "translation", clock, origin)
        self.target["animations"] = [c for c in clips if c["channels"]]

    def save(self, folder):
        dst = self.target
        mat_json = json.dumps(dst["materials"])
        extensions = [e for e in self.src.get("extensionsUsed", []) if e in mat_json]
        if extensions:
            dst["extensionsUsed"] = extensions
        dst["buffers"] = [{"byteLength": len(self.buf)}]
        self.buf.extend(b"\0" * (-len(self.buf) % 4))
        meta = json.dumps(dst, ensure_ascii=False, separators=(",", ":")).encode()
        meta += b" " * (-len(meta) % 4)
        n = 28 + len(meta) + len(self.buf)
        path = folder / (self.label + ".glb")
        with path.open("wb") as f:
            f.write(struct.pack("<4s3I4s", b"glTF", 2, n, len(meta), b"JSON"))
            f.write(meta)
            f.write(struct.pack("<I4s", len(self.buf), b"BIN\0"))
            f.write(self.buf)
        print(path.name, n, "bytes", len(dst["meshes"]), "meshes", len(dst["animations"]), "clips")


if __name__ == "__main__":
    document, raw_data = read_file(SOURCE)
    DEST.mkdir(parents=True, exist_ok=True)
    for code, joint, number in STORES:
        item = Store(document, raw_data, code)
        item.assemble(joint, number)
        item.save(DEST)
