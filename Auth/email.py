from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import EmailMultiAlternatives

frontend_url = settings.FRONTEND_URL


def otp_creation():
    import random
    otp = random.randint(100000, 999999)
    return otp

def send_welcome_email(user_email):
    otp = otp_creation()
    subject = 'Welcome to our platform!'
    context = {'url' : f"{frontend_url}/verify?email={user_email}&otp={otp}"}
    html_content = render_to_string('email.html', context)
    text_content = strip_tags(html_content)
    email = [user_email]
    email = EmailMultiAlternatives(subject, text_content, settings.EMAIL_HOST_USER, email)   
    email.attach_alternative(html_content, "text/html")
    email.send()
    return otp
    