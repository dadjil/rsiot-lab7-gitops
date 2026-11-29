APP = "rules"


def payload(version: str) -> dict[str, str]:
    return {"app": APP, "version": version, "commit": version}
