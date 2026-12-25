#!/usr/bin/env python3
"""仅将扩展清单和其中声明的主题、图标打包为可复现的 VSIX。"""

import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent.parent
CONTENT_TYPES = b"""<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
    <Default Extension="json" ContentType="application/json"/>
    <Default Extension="png" ContentType="image/png"/>
    <Default Extension="vsixmanifest" ContentType="text/xml"/>
</Types>"""


def asset_path(value, suffix):
    path = Path(value)
    if path.suffix != suffix or path.is_absolute() or ".." in path.parts:
        raise ValueError(f"资源必须是扩展目录内的 {suffix} 文件：{path}")
    return path


def vsix_manifest(package, icon):
    root = ET.Element("PackageManifest", Version="2.0.0",
                      xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011")
    metadata = ET.SubElement(root, "Metadata")
    ET.SubElement(metadata, "Identity", Language="en-US", Id=package["name"],
                  Version=package["version"], Publisher=package["publisher"])
    ET.SubElement(metadata, "DisplayName").text = package["displayName"]
    ET.SubElement(metadata, "Description").text = package["description"]
    ET.SubElement(metadata, "Categories").text = ",".join(package["categories"])
    properties = ET.SubElement(metadata, "Properties")
    ET.SubElement(properties, "Property", Id="Microsoft.VisualStudio.Code.Engine",
                  Value=package["engines"]["vscode"])
    ET.SubElement(metadata, "Icon").text = icon
    installation = ET.SubElement(root, "Installation")
    ET.SubElement(installation, "InstallationTarget", Id="Microsoft.VisualStudio.Code")
    ET.SubElement(root, "Dependencies")
    assets = ET.SubElement(root, "Assets")
    ET.SubElement(assets, "Asset", Type="Microsoft.VisualStudio.Code.Manifest",
                  Path="extension/package.json", Addressable="true")
    ET.SubElement(assets, "Asset", Type="Microsoft.VisualStudio.Services.Icons.Default",
                  Path=icon, Addressable="true")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def main():
    manifest = (ROOT / "package.json").read_bytes()
    package = json.loads(manifest)
    icon = asset_path(package["icon"], ".png")
    icon_member = f"extension/{icon.as_posix()}"
    files = {
        "[Content_Types].xml": CONTENT_TYPES,
        "extension.vsixmanifest": vsix_manifest(package, icon_member),
        "extension/package.json": manifest,
        icon_member: (ROOT / icon).read_bytes(),
    }
    for theme in package["contributes"]["themes"]:
        path = asset_path(theme["path"], ".json")
        files[f"extension/{path.as_posix()}"] = (ROOT / path).read_bytes()

    with ZipFile(ROOT / f"{package['name']}.vsix", "w") as archive:
        for name, data in files.items():
            # 使用 ZipInfo 的固定时间戳，不继承源文件的修改时间。
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)


if __name__ == "__main__":
    main()
