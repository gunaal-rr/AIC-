def personalize_email(base_email, receiver):
    body = base_email["body"]

    body = body.replace("{name}", receiver["name"])
    body = body.replace("{company}", receiver["company"])

    return {
        "subject": base_email["subject"],
        "body": body
    }