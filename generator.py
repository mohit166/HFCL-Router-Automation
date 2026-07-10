"""
generator.py

Render a router configuration from a Jinja2 template.
"""

from pathlib import Path
from jinja2 import Environment, FileSystemLoader


class ConfigGenerator:
    def __init__(self, template_dir="templates"):
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            trim_blocks=True,
            lstrip_blocks=True
        )

    def generate(self, router_data: dict,
                 output_file: str,
                 template_name="hfcl_router.j2"):

        # Load template
        template = self.env.get_template(template_name)

        # Replace all variables
        rendered_config = template.render(**router_data)

        # Create output directory if it doesn't exist
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)

        # Write configuration
        with open(output_file, "w") as f:
            f.write(rendered_config)

        return output_file

if __name__ == "__main__":

    router = {
        "hostname": "WB-MET-NDK-110130-SEORABERIAJALPAI-II-MR",
        "management_ip": "10.94.11.236",
        "loopback": "10.152.11.236",
        "router_id": "10.152.11.236",
        "rd": "10.152.11.236:1000",
        "neighbor1": "10.152.11.225",
        "neighbor2": "10.152.11.226",
        "p2p_desc1": "FIRST LINK",
        "p2p_desc2": "SECOND LINK",
        "p2p_ip1": "10.97.32.125",
        "p2p_ip2": "10.97.32.127",
        "rack_name": "WB-MET-NDK-110130-SEORABERIAJALPAI-II-GR",
        "rack_ip": "10.96.69.50",
        "net_id": "49.0001.0101.5201.1236.00"
    }

    generator = ConfigGenerator()

    output = generator.generate(
        router,
        "output/test.cfg"
    )

    print(f"Configuration generated: {output}")
