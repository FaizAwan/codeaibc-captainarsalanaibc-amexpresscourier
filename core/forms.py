from django import forms

from core.models import ContactMessage, SubscriptionPayment


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "input", "placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"class": "input", "placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"class": "input", "placeholder": "03XX-XXXXXXX"}),
            "subject": forms.TextInput(attrs={"class": "input", "placeholder": "How can we help?"}),
            "message": forms.Textarea(attrs={"class": "input", "rows": 5, "placeholder": "Write your message"}),
        }


class SubscriptionPaymentForm(forms.ModelForm):
    class Meta:
        model = SubscriptionPayment
        fields = ["method", "reference"]
        widgets = {
            "method": forms.Select(attrs={"class": "input"}),
            "reference": forms.TextInput(
                attrs={"class": "input", "placeholder": "Transaction ID / reference number"}
            ),
        }

    def clean_reference(self):
        reference = self.cleaned_data["reference"].strip()
        if len(reference) < 4:
            raise forms.ValidationError("Please enter a valid transaction reference.")
        return reference