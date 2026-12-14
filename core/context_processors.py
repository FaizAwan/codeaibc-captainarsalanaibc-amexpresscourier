from django.conf import settings


def brand(request):
    """Make AM Express branding available in every template."""
    return {
        "company_name": settings.COMPANY_NAME,
        "company_tagline": settings.COMPANY_TAGLINE,
        "subscription_price_pkr": settings.SUBSCRIPTION_PRICE_PKR,
    }