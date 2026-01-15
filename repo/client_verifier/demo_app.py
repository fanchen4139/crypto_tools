import typer

from client_verifier.verify import (
    STATUS_EXPIRED,
    STATUS_INVALID_PROOF,
    STATUS_NOT_THIS_MACHINE,
    STATUS_OK,
    verify_license,
)

app = typer.Typer(add_completion=False)


@app.command()
def main(license: str = typer.Option("license.lic", help="License file")) -> None:
    result = verify_license(license)
    status = result.get("status")
    if status == STATUS_OK:
        typer.echo("license OK")
    elif status == STATUS_INVALID_PROOF:
        typer.echo("license proof invalid")
    elif status == STATUS_EXPIRED:
        typer.echo("license expired")
    elif status == STATUS_NOT_THIS_MACHINE:
        typer.echo("license not for this machine")
    else:
        typer.echo(f"unknown status: {status}")


if __name__ == "__main__":
    app()
