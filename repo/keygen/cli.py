import sys
import uuid
from typing import Dict

import typer

from common.fingerprint.fingerprint import collect_fingerprints
from common.license_codec import save_license
from common.marker import marker_exists, write_marker
from common.proof import generate_proof
from common.timeutil import plus_days, to_iso, utc_now

app = typer.Typer(add_completion=False)


@app.command()
def generate(out: str = typer.Option("license.lic", help="Output license path")) -> None:
    if marker_exists():
        typer.echo("已执行过：此机器上的 keygen 已运行一次。")
        raise typer.Exit(code=1)

    issued = utc_now()
    payload: Dict[str, object] = {
        "license_id": str(uuid.uuid4()),
        "issued_at": to_iso(issued),
        "expires_at": to_iso(plus_days(issued, 365)),
        "fingerprints": collect_fingerprints(),
        "product": "demo",
        "issuer": "offline-keygen",
    }
    proof = generate_proof(payload)
    license_file = {
        "payload": payload,
        "proof": {"type": "HMAC-SHA256", "value_b64": proof},
    }
    save_license(out, license_file)
    if not write_marker():
        typer.echo("警告：未能写入运行标记，仍可能再次生成。")
    typer.echo(f"已生成 license: {out}")


if __name__ == "__main__":
    app()
