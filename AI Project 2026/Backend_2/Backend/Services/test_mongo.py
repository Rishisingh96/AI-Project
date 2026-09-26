from Services.email_service import EmailService


email_service = EmailService()

result = email_service.send_email(
    to_email="ruchikafulera@gmail.com",
    subject="Cold Email Agent - SMTP Test",
    body=(
        "This is a test email from the "
        "Cold Email Agent project."
    ),
)

print(result)